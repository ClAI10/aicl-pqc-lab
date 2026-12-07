# Read-only validation on macOS

Run these blocks in Bash (`/bin/bash`) on a Mac you control. Each network test opens a fresh client connection. Use an existing Tailscale login, a verified GitHub host key and an authorized TLS endpoint. No sign-in, installation, host-key enrollment or configuration edit is part of the procedure. Run each block as a unit so the process status is captured before the next command. Filters print selected fields only.

Use a fresh Bash session with shell tracing off. The TLS commands below clear the TLS key-log environment variable for each client invocation. Stop a stalled probe with Ctrl-C and record the outcome. Perform the TLS setup and its two probes in the same shell.

## 1. SSH capability and preference · offline

```bash
/usr/bin/ssh -V
/usr/bin/ssh -Q kex | awk '/^(mlkem768x25519-sha256|sntrup761x25519-sha512(@openssh.com)?)$/'
awk 'tolower($1)=="kexalgorithms" && $2=="^ecdh-sha2-nistp256"{print "Apple policy prepends P-256"}' /etc/ssh/crypto.conf
```

For a trusted local SSH configuration, inspect effective preferences. SSH can evaluate existing `Match exec` directives during configuration parsing. Use the isolated comparison alone if the configuration contains unfamiliar hooks.

```bash
kex_order() {
  awk '$1=="kexalgorithms" {
    n=split($2,a,",")
    for(i=1;i<=n;i++) {
      if(a[i]=="mlkem768x25519-sha256" || a[i]=="sntrup761x25519-sha512" ||
         a[i]=="ecdh-sha2-nistp256" || a[i]=="curve25519-sha256")
        print i, a[i]
    }
  }'
}
/usr/bin/ssh -G -T github.com 2>/dev/null | kex_order
# Isolated comparison using the two lab preferences and the built-in defaults.
/usr/bin/ssh -G -T -F /dev/null \
  -o KexAlgorithms=^mlkem768x25519-sha256,sntrup761x25519-sha512 github.com | kex_order
```

Positions are one-based. A classical algorithm appearing later shows fallback is available when the peer shares it. Only a handshake can show which algorithm the peer and client select. [OpenSSH configuration](https://man.openbsd.org/ssh_config.5)

## 2. GitHub SSH · one group per fresh connection

GitHub must already recognize an available SSH credential. This test uses the standard SSH agent/default identities and known-hosts paths. It bypasses custom SSH profiles, persistent multiplexing and automatic host-key updates. A machine that requires custom identities or routing can produce an inconclusive result.

Start with an empty Bash array (`trust_options=()`) for the standard trust files. If strict checking reports an **unknown** host, use the optional procedure below before repeating this loop. Stop on a changed or revoked key or a fingerprint mismatch. Never suppress the warning.

```bash
(
  for group in sntrup761x25519-sha512 mlkem768x25519-sha256 sntrup761x25519-sha512@openssh.com; do
    printf 'Requested %s\n' "$group"
    if ssh_output=$(/usr/bin/ssh -F /dev/null -vT -o BatchMode=yes -o ConnectTimeout=10 \
      -o StrictHostKeyChecking=yes -o UpdateHostKeys=no -o ControlMaster=no \
      ${trust_options[@]+"${trust_options[@]}"} -o "KexAlgorithms=$group" git@github.com </dev/null 2>&1); then
      ssh_exit=0
    else
      ssh_exit=$?
    fi
    if ! markers=$(awk -v group="$group" -v ssh_exit="$ssh_exit" '
      { sub(/\r$/, "") }
      /^debug1: kex: algorithm: / && $NF==group {
        selected=1
        print "Selected", $NF
      }
      /^debug1: Host \047github[.]com\047 is known and matches the .* host key[.]$/ && selected { trusted=1 }
      /^debug1: SSH2_MSG_NEWKEYS sent$/ && trusted { sent=1 }
      /^debug1: SSH2_MSG_NEWKEYS received$/ && sent { received=1 }
      /Host key verification failed|REMOTE HOST IDENTIFICATION HAS CHANGED|REVOKED HOST KEY/ {
        host_failed=1
        print "Host verification failed"
      }
      /^Authenticated to .* using "publickey"[.]$/ && received { verified=1 }
      /^Hi [^!]+! You\047ve successfully authenticated, but GitHub does not provide shell access[.]$/ && verified {
        greeting=1
      }
      END {
        if (!host_failed && sent) print "NEWKEYS sent"
        if (!host_failed && received) print "NEWKEYS received"
        if (ssh_exit==1 && received && verified && greeting && !host_failed)
          print "GitHub account authenticated"
      }' <<< "$ssh_output"); then
      printf 'SSH evidence filter failed (SSH exit %s)\n' "$ssh_exit" >&2
      exit 2
    fi
    if [[ -n $markers ]]; then printf '%s\n' "$markers"; fi
    printf 'ssh exit %s\n' "$ssh_exit"
  done
)
```

The authentication marker requires the requested group, a verified host, both NEWKEYS messages, the client’s public-key authentication event, the GitHub greeting and exit 1 on the same connection. GitHub documents exit 1 for its successful shell-free test. Other combinations leave authentication unverified. A block exit of 0 means the loop ran and the filters completed. Confirm authentication only for an attempt that prints `GitHub account authenticated`. If the evidence filter fails, the block stops with exit 2 and discards that attempt’s markers. Treat it as a validation error. If the peer lacks the requested spelling, record a failed or inconclusive probe. The vendor-suffixed SNTRUP alias is a distinct wire name. Testing it separately is a new experiment. [GitHub SSH test](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection)

### Optional process-only host trust for an unknown GitHub host

Inspect the presented public fingerprint and compare it with the current Ed25519 value on GitHub’s official fingerprint page. An unauthenticated scan or a debug line alone cannot establish identity. For the repeat, copy the official Ed25519 known-hosts record and its fingerprint from the official reference into the two private prompts below. The function checks the exact host, key type and digest before enabling the extra record. The strict SSH loop above still checks the actual connection against the trusted key. This method requires no persistent change. [GitHub SSH fingerprints](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints)

```bash
prepare_github_pin() {
  trust_options=()
  local record expected actual blob
  read -rsp 'Official GitHub Ed25519 host record: ' record || return 1
  printf '\n'
  read -rsp 'Official Ed25519 SHA256 fingerprint: ' expected || return 1
  printf '\n'
  [[ $record =~ ^github[.]com[[:space:]]ssh-ed25519[[:space:]]([A-Za-z0-9+/=]+)$ ]] || return 1
  blob=${BASH_REMATCH[1]}
  actual=$(printf '%s\n' "$record" | ssh-keygen -E sha256 -lf - 2>/dev/null | awk '{print $2}')
  [[ $expected == SHA256:* && $actual == "$expected" ]] || return 1
  trust_options=(-o HostKeyAlgorithms=ssh-ed25519
                 -o "KnownHostsCommand=/bin/echo github.com ssh-ed25519 $blob")
}
prepare_github_pin && printf 'Official pin prepared for this shell.\n'
```

Use the loop only after the pin is confirmed. Clear `trust_options` after testing. If account authentication fails after NEWKEYS, record the denial separately.

## 3. Tailscale path and hybrid status

Keep both devices on the same known LAN. Enter the peer’s Tailscale IP privately when prompted. The status filter matches that peer alone. The CLI must support verbose peer status. Each ping runs through to the requested count even after a direct reply.

```bash
(
  read -rsp 'Peer Tailscale IP: ' peer || exit 1
  [[ -n $peer ]] || exit 1
  set -o pipefail
  if markers=$(
    exec 3>&2 2>/dev/null
    failed() {
      printf 'Tailscale %s producer=%s filter=%s\n' "$1" "$2" "$3" >&3
      exit 1
    }
    tailscale ping --c 10 --until-direct=false "$peer" 2>/dev/null |
      awk '/^pong / && $NF ~ /^[0-9]+([.][0-9]+)?(ms|µs|s)$/ {
        path=($0 ~ / via DERP\(/ ? "DERP" : ($0 ~ / via (\[[[:xdigit:]:]+\]|[0-9.]+):[0-9]+ in / ? "direct" : "unclassified"))
        unit=$NF; sub(/^[0-9.]+/, "", unit)
        print ++n, path, ($NF+0)*(unit=="s" ? 1000 : (unit=="µs" ? 0.001 : 1)), "ms"
      }' || failed ping "${PIPESTATUS[@]}"
    tailscale status --verbose 2>/dev/null | awk -v peer="$peer" '
      $1==peer {found=1; print (($5=="active;" || $5=="idle;") && ($6=="hybrid-pq;" || $6=="hybrid-pq") ? "hybrid-pq present" : "hybrid-pq label absent")}
      END {if(!found) print "peer status unavailable"}' || failed status "${PIPESTATUS[@]}"
    # TSMP sends traffic through WireGuard. Sample the same peer immediately afterward.
    tailscale ping --tsmp --c 1 --timeout=4s "$peer" 2>/dev/null |
      awk '/^pong from /{print "TSMP reply"}' || failed TSMP "${PIPESTATUS[@]}"
    tailscale status --json 2>/dev/null | PEER="$peer" python3 -c '
import json, os, sys

def unique_object(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return fields

try:
    document = json.load(sys.stdin, object_pairs_hook=unique_object)
    peers = document["Peer"]
    if not isinstance(peers, dict):
        raise ValueError
    matches = []
    for row in peers.values():
        addresses = row["TailscaleIPs"]
        if not isinstance(addresses, list) or not all(isinstance(ip, str) for ip in addresses):
            raise ValueError
        if os.environ["PEER"] in addresses:
            matches.append(row.get("Protocol"))
except (ValueError, TypeError, KeyError):
    sys.exit("Peer status unavailable")
value = matches[0] if len(matches) == 1 else None
print("protocol", value if value in ("wg-v1", "wg-v1-ts-pqh-v1") else "unavailable or unknown")
    ' || failed JSON "${PIPESTATUS[@]}"
    tailscale status --verbose 2>/dev/null | awk -v peer="$peer" '
      $1==peer {for(i=5;i<=NF;i++) if($i ~ /^hybrid-pq[;,]?$/) seen=1; found=1}
      END {print (found && seen ? "hybrid marker present" : "hybrid marker unconfirmed")}' || failed marker "${PIPESTATUS[@]}"
  ); then
    printf '%s\n' "$markers"
  else
    printf 'Tailscale probe or filter failed\n' >&2
    exit 1
  fi
)
```

The Tailscale block buffers its sanitized output until all commands and filters succeed. A nonzero block status discards all markers. The Python 3 filter rejects repeated keys in any JSON object, including identical values. A TSMP reply and the matching peer’s current protocol field support session-level interpretation. Record an absent or unknown field as inconclusive.

Count the classified replies. Leave unfamiliar formats unclassified. A direct route identifies the path. The verbose status label supplies separate evidence about the peer handshake at inspection time. A missing label or row leaves the hybrid observation unconfirmed. [Tailscale CLI](https://tailscale.com/docs/reference/tailscale-cli)

## 4. Homebrew OpenSSL and curl · TLS 1.3

Continue to the connection probes only after the setup block returns zero. Use the formula paths to distinguish the Homebrew clients from the system clients. Set a DNS name only, without a scheme, port or path. Use a direct endpoint that supports TLS 1.3 and the target group and has a certificate trusted by the local clients. These commands do not change DNS, trust stores or client settings.

```bash
tls_setup() {
  local prefix capabilities
  prefix=$(brew --prefix openssl@4) || return 1
  ossl="$prefix/bin/openssl"
  prefix=$(brew --prefix curl) || return 1
  bcurl="$prefix/bin/curl"
  if capabilities=$(
    exec 2>/dev/null
    set -o pipefail
    "$ossl" version | awk '{print $1,$2}' || exit 1
    "$ossl" list -tls1_3 -tls-groups | tr ': ' '\n\n' | awk '$0=="X25519MLKEM768"' || exit 1
    "$bcurl" -q --version | awk 'NR==1{print $1,$2;for(i=1;i<=NF;i++)if($i~/^OpenSSL\//)print $i}' || exit 1
  ); then
    printf '%s\n' "$capabilities"
  else
    printf 'TLS capability probe or filter failed\n' >&2
    return 1
  fi
  read -rsp 'Authorized TLS DNS name: ' target && [[ -n $target ]]
}
tls_setup
```

```bash
(
  set -o pipefail
  if markers=$(
    exec 3>&2 2>/dev/null
    env -u SSLKEYLOGFILE "$ossl" s_client -brief -tls1_3 -groups X25519MLKEM768 \
      -connect "${target}:443" -servername "$target" \
      -verify_hostname "$target" -verify_return_error </dev/null 2>&1 |
      awk '/^CONNECTION ESTABLISHED$/ {established=1; print}
           /^Protocol version: TLSv1\.3$/ {tls13=1; print}
           /^Verification: OK$/ {verified=1; print}
           /^(Negotiated TLS1.3 group|Peer Temp Key|Server Temp Key): X25519MLKEM768([, ]|$)/ {print "Selected X25519MLKEM768"}
           END {if (!(established && tls13 && verified)) exit 1}' || {
        printf 'OpenSSL producer=%s filter=%s\n' "${PIPESTATUS[@]}" >&3
        exit 1
      }
  ); then
    printf '%s\n' "$markers"
  else
    printf 'OpenSSL probe or filter failed\n' >&2
    exit 1
  fi
)
```

A nonzero OpenSSL block status discards all markers. For a successful sample, require handshake establishment, TLS 1.3, successful certificate verification and exit zero. The hostname option binds verification to the intended DNS identity. With one permitted group and no supplied session for resumption, a completed handshake also gives constrained evidence of selection if the build omits the selected-group line. Record that as an inference.

```bash
env -u SSLKEYLOGFILE "$bcurl" -q --disallow-username-in-url --globoff --noproxy '*' --silent --output /dev/null --head --max-time 15 \
  --tlsv1.3 --tls-max 1.3 --curves X25519MLKEM768 \
  --write-out 'verify=%{ssl_verify_result} http=%{response_code}\n' \
  "https://${target}/" 2>/dev/null
printf 'curl exit %s\n' "$?"
unset target
```

Use the OpenSSL-backed curl build. For a fresh process, exit zero, verify zero and a real HTTP status establish a verified HTTPS exchange under the single-group constraint. An HTTP error such as 405 still shows that the peer answered HEAD. It does not establish application login. A zero verification field on a failed transfer proves nothing. [OpenSSL s_client](https://docs.openssl.org/4.1/man1/openssl-s_client/) · [curl options](https://curl.se/docs/manpage.html)

## 5. Brave · browser observation

Open an authorized HTTPS test page in Brave and reload it. Inspect the connection details for the page origin in Developer Tools’ Security panel, where available. Transcribe only the TLS version, selected group if explicitly displayed, and certificate status. Record whether the result came from the browser or a diagnostic page reporting its own connection. If the browser displays only a secure indicator, record only that observation. A successful curl test cannot establish which group Brave used.

For the closure run, the test origin was the public Cloudflare HTTPS robots document (`www.cloudflare.com/robots.txt`). Use a fresh private browser session and a network load with cache disabled. The automated run also disabled QUIC for that session to exercise TLS over TCP. Match the top-level document response to the intended URL. In the browser’s DevTools protocol, read `Network.responseReceived` for the document and check `securityDetails.protocol`, `securityDetails.keyExchangeGroup`, `securityState` and HTTP status. Require a corresponding `Network.loadingFinished` for the same request. Keep only those fields and the cache outcome.
