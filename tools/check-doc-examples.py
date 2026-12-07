#!/usr/bin/env python3
"""Exercise documentation examples with offline synthetic fixtures."""
import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASH = ("/bin/bash", "--noprofile", "--norc")
GROUPS = ("sntrup761x25519-sha512", "mlkem768x25519-sha256",
          "sntrup761x25519-sha512@openssh.com")
TRUST = "debug1: Host 'github.com' is known and matches the ED25519 host key."
SENT = "debug1: SSH2_MSG_NEWKEYS sent"
RECEIVED = "debug1: SSH2_MSG_NEWKEYS received"
AUTH = 'Authenticated to github.com using "publickey".'
GREETING = "Hi synthetic-account! You've successfully authenticated, but GitHub does not provide shell access."
OK = "GitHub account authenticated"
FIXTURE_SHELL = r'''
fixture_ssh() {
    local argument
    if (( require_pin )); then
        for argument; do
            if [[ $argument == "KnownHostsCommand=/bin/echo github.com synthetic" ]]; then
                printf '%s' "$fixture"
                return "$fixture_exit"
            fi
        done
        return 99
    fi
    printf '%s' "$fixture"
    return "$fixture_exit"
}
awk() { command "${awk_command[@]}" "$@"; }
trust_options=()
if (( require_pin )); then
    trust_options=(-o "KnownHostsCommand=/bin/echo github.com synthetic")
fi
'''


def blocks(text):
    return re.findall(r"^\x60\x60\x60bash\n(.*?)^\x60\x60\x60[ \t]*$", text, re.M | re.S)


def ssh_block(text):
    section = text.split("## 2. GitHub SSH", 1)[1].split("### Optional process-only", 1)[0]
    [block] = blocks(section)
    assert block.count("/usr/bin/ssh") == 1, "expected a single SSH command to stub"
    assert "-o StrictHostKeyChecking=yes" in block
    assert "-o UpdateHostKeys=no" in block
    return block.replace("/usr/bin/ssh", "fixture_ssh", 1)


def marker(group):
    return "debug1: kex: algorithm: " + group


def run_shell(script, strict=True, stdin=None):
    flags = ("-euo", "pipefail") if strict else ()
    with tempfile.TemporaryDirectory() as temp:
        # Use shell built-ins and the explicitly resolved AWK executable only.
        env = {"HOME": temp, "PATH": temp, "LC_ALL": "C"}
        return subprocess.run(
            [*BASH, *flags, "-c", script], cwd=temp, env=env, text=True,
            capture_output=True, timeout=8, input=stdin,
        )


def test_block(block, fixture, ssh_exit, engine, override="", require_pin=False):
    assignments = (
        f"fixture={shlex.quote(fixture)}\nfixture_exit={ssh_exit}\n"
        f"require_pin={int(require_pin)}\nawk_command=({shlex.join(engine)})\n"
    )
    return run_shell(assignments + FIXTURE_SHELL + override + "\n" + block)


def check_pipeline_status():
    # The old example printed the producer status and let printf determine
    # the block status. Capture both statuses immediately for comparison.
    pipeline = "(exit 1) | (exit 2)\n"
    legacy = run_shell(pipeline + r'''printf 'ssh exit %s\n' "${PIPESTATUS[0]}"''', strict=False)
    actual = run_shell(pipeline + r'''parts=("${PIPESTATUS[@]}")
printf '%s %s\n' "${parts[0]}" "${parts[1]}"''', strict=False)
    assert (legacy.returncode, legacy.stdout) == (0, "ssh exit 1\n")
    assert (actual.returncode, actual.stdout) == (0, "1 2\n")
    print("PASS Bash status control: producer=1, filter=2, legacy block=0")


def check_ssh(candidate, engine):
    corrected = ssh_block(candidate)
    good = [marker(GROUPS[1]), TRUST, SENT, RECEIVED, AUTH, GREETING]
    scenarios = []
    for group in GROUPS:
        scenarios.append(("positive " + group,[marker(group),TRUST,SENT,RECEIVED,AUTH,GREETING],1,group,True,True,True))
    scenarios += [
        ("selection only", [good[0]], 255, GROUPS[1], False, False, False),
        ("unknown algorithm", [marker("curve25519-sha256"), *good[1:]], 1, None, False, False, False),
        ("missing host confirmation", [good[0], *good[2:]], 1, GROUPS[1], False, False, False),
        ("different verified host", [good[0], TRUST.replace("github.com", "example.test"), *good[2:]], 1, GROUPS[1], False, False, False),
        ("missing NEWKEYS sent", [*good[:2], *good[3:]], 1, GROUPS[1], False, False, False),
        ("missing NEWKEYS received", [*good[:3], *good[4:]], 1, GROUPS[1], True, False, False),
        ("greeting only after transport", [*good[:4], GREETING], 1, GROUPS[1], True, True, False),
        ("authentication event only", good[:-1], 1, GROUPS[1], True, True, False),
        ("password instead of public key", [*good[:4], AUTH.replace("publickey","password"),GREETING], 1, GROUPS[1], True, True, False),
        ("unrelated greeting substring", [*good[:5],"banner: "+GREETING], 1, GROUPS[1], True, True, False),
        ("out-of-order greeting", [*good[:4],GREETING,AUTH], 1, GROUPS[1], True, True, False),
        ("host failure and apparent success", [*good,"Host key verification failed."], 1, GROUPS[1], False, False, False),
        ("revoked host and apparent success", [*good,"WARNING: REVOKED HOST KEY DETECTED!"], 1, GROUPS[1], False, False, False),
        ("changed host and apparent success", [*good,"WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!"], 1, GROUPS[1], False, False, False),
        ("SSH exit 255 despite complete markers", good, 255, GROUPS[1], True, True, False),
        ("SSH exit 0 despite complete markers", good, 0, GROUPS[1], True, True, False),
    ]
    total = 0
    for endline in ("\n", "\r\n"):
        for name, lines, exit_code, group, sent, received, success in scenarios:
            fixture = endline.join(lines) + endline
            result = test_block(corrected, fixture, exit_code, engine)
            assert result.returncode == 0 and not result.stderr, (name, result.returncode, result.stderr)
            shown = result.stdout.splitlines()
            expected = [f"Selected {group}"] if group else []
            assert [line for line in shown if line.startswith("Selected ")] == expected, name
            assert shown.count("NEWKEYS sent") == int(sent), name
            assert shown.count("NEWKEYS received") == int(received), name
            assert shown.count(OK) == int(success), name
            assert shown.count(f"ssh exit {exit_code}") == len(GROUPS), name
            assert not any("synthetic-account" in line for line in shown), name
            total += 1
    assert total == 38

    fixture = "\n".join([marker(GROUPS[0]), *good[1:]]) + "\n"
    assert corrected.count('sub(/\\r$/, "")') == 1
    bad_syntax = corrected.replace('sub(/\\r$/, "")', 'sub(/\\r$/, )', 1)
    partial_filter = 'awk() { printf "GitHub account authenticated\\n"; return 2; }'
    for block, override in ((bad_syntax, ""), (corrected, partial_filter)):
        result = test_block(block, fixture, 1, engine, override)
        assert result.returncode == 2 and "SSH evidence filter failed" in result.stderr
        assert result.stdout.splitlines() == ["Requested " + GROUPS[0]]
    pin = test_block(corrected, fixture, 1, engine, require_pin=True)
    assert pin.returncode == 0 and not pin.stderr and pin.stdout.splitlines().count(OK) == 1
    print(f"PASS {total} LF/CRLF cases, two AWK failure controls, and host pin argument preservation")


def check_documentation(engine):
    shell_count = awk_count = 0
    documents = [*sorted(ROOT.glob("*.md")), *sorted((ROOT / "docs").rglob("*.md"))]
    for path in documents:
        for block in blocks(path.read_text()):
            result = subprocess.run([*BASH, "-n"], input=block, text=True, capture_output=True, timeout=8)
            assert result.returncode == 0, (path.relative_to(ROOT), result.stderr)
            shell_count += 1
            for program in re.findall(r"\bawk(?:\s+-v\s+[\w_]+=(?:\"[^\"]*\"|\S+))*\s+'([^']*)'", block):
                result = subprocess.run(
                    [*engine, "-v", "group=mlkem768x25519-sha256", "-v", "ssh_exit=1",
                     "-v", "peer=synthetic", program],
                    input="CONNECTION ESTABLISHED\nProtocol version: TLSv1.3\nVerification: OK\n",
                    text=True, capture_output=True, timeout=8,
                )
                assert result.returncode == 0 and not result.stderr, (path.relative_to(ROOT), result.stderr)
                awk_count += 1
    assert shell_count >= 1 and awk_count >= 1, "no shell or AWK examples exercised"
    print(f"PASS {shell_count} Bash blocks and {awk_count} AWK programs")


def check_network_blocks(candidate, engine):
    section = candidate.split("## 3. Tailscale", 1)[1]
    tailscale, tls = section.split("## 4. Homebrew", 1)
    [peer_block] = blocks(tailscale)
    setup, connection, _ = blocks(tls.split("## 5. Brave", 1)[0])

    # Each producer and filter emits its normal output first. Inject the fault
    # afterward to exercise the real block's handling of partial output.
    fixtures = r'''
stage() {
    local kind=$1 count=0
    if [[ -f $HOME/$kind ]]; then read -r count < "$HOME/$kind"; fi
    count=$((count + 1))
    printf '%s\n' "$count" > "$HOME/$kind"
    if [[ $fault == "$kind$count" ]]; then
        printf 'private-fixture-detail\n' >&2
        return 7
    fi
}
tailscale() {
    case "$1 $2" in
        "ping --c"|"ping --tsmp") echo 'pong from synthetic via 192.0.2.1:123 in 12ms' ;;
        "status --verbose") echo '192.0.2.1 synthetic x x active; hybrid-pq;' ;;
        "status --json") printf '%s\n' "$payload" ;;
        *) return 99 ;;
    esac
    stage producer
}
env() {
    [[ $* == *"-verify_return_error"* && $* == *"-verify_hostname lab.test"* ]] || return 99
    printf '%s\n' 'CONNECTION ESTABLISHED' 'Protocol version: TLSv1.3'
    if [[ $fault != incomplete ]]; then echo 'Verification: OK'; fi
    echo 'Peer Temp Key: X25519MLKEM768'
    stage producer
}
awk() { "${awk_engine[@]}" "$@" && stage filter; }
python3() { "$python" "$@" && stage filter; }
tr() { /usr/bin/tr "$@" && stage filter; }
brew() { echo "$HOME"; }
target=lab.test
ossl=fixture
'''
    # Homebrew commands are invoked by absolute path in the setup example.
    setup_clients = r'''
/bin/mkdir "$HOME/bin"
for client in openssl curl; do
    printf '%s\n' '#!/bin/bash' 'case "$1" in' \
        'version) echo "OpenSSL fixture" ;;' \
        'list) echo "X25519MLKEM768" ;;' \
        '-q) echo "curl fixture OpenSSL/fixture" ;;' \
        '*) exit 99 ;;' 'esac' \
        '[[ "$1" != "$FAIL_CLIENT" ]]' > "$HOME/bin/$client"
    /bin/chmod 700 "$HOME/bin/$client"
done
'''
    peer = "192.0.2.1"
    row = {"TailscaleIPs": [peer], "Protocol": "wg-v1-ts-pqh-v1"}
    healthy = json.dumps({"Peer": {"test": row}})
    prefix = (f"awk_engine=({shlex.join(engine)})\n"
              f"python={shlex.quote(sys.executable)}\n")
    total = 0

    def probe(block, fault="", payload=healthy, client=""):
        nonlocal total
        total += 1
        settings = (f"fault={shlex.quote(fault)}\npayload={shlex.quote(payload)}\n"
                    f"export FAIL_CLIENT={shlex.quote(client)}\n")
        script = prefix + settings + fixtures
        if block == setup:
            script += setup_clients
        return run_shell(script + "\n" + block, stdin=peer + "\n")

    def reject(result):
        assert result.returncode != 0 and not result.stdout, result
        lines = result.stderr.splitlines()
        assert lines[-1] in {
            "Tailscale probe or filter failed", "OpenSSL probe or filter failed",
            "TLS capability probe or filter failed",
        }, result.stderr
        if lines[-1].startswith("TLS capability"):
            assert len(lines) == 1
        else:
            assert len(lines) == 2 and re.fullmatch(
                r"(?:Tailscale (?:ping|status|TSMP|JSON|marker)|OpenSSL) producer=\d+ filter=\d+",
                lines[0],
            ), result.stderr

    for block, expected, producers, filters in (
        (peer_block, ["1 direct 12 ms", "hybrid-pq present", "TSMP reply",
                      "protocol wg-v1-ts-pqh-v1", "hybrid marker present"], 5, 5),
        (connection, ["CONNECTION ESTABLISHED", "Protocol version: TLSv1.3",
                      "Verification: OK", "Selected X25519MLKEM768"], 1, 1),
        (setup, ["OpenSSL fixture", "X25519MLKEM768", "curl fixture", "OpenSSL/fixture"], 0, 4),
    ):
        result = probe(block)
        assert result.returncode == 0 and result.stdout.splitlines() == expected and not result.stderr, result
        for kind, count in (("producer", producers), ("filter", filters)):
            for index in range(1, count + 1):
                failure = probe(block, fault=f"{kind}{index}")
                reject(failure)
                if block != setup:
                    assert kind + "=7" in failure.stderr, failure.stderr
    reject(probe(connection, fault="incomplete"))
    for client in ("version", "list", "-q"):
        reject(probe(setup, client=client))

    for payload in ("broken JSON", "[]", "{}", '{"Peer":null}', '{"Peer":[]}',
                    '{"Peer":{"x":null}}', '{"Peer":{"x":{"TailscaleIPs":"192.0.2.1"}}}',
                    '{"Peer":{"x":{"TailscaleIPs":[17]}}}'):
        reject(probe(peer_block, payload=payload))
    # Build the repeated members as JSON text so a Python dict cannot collapse them.
    peer_map = json.dumps({"test": row})
    for payload in (
        '{"Peer":{}, "Peer":' + peer_map + '}',
        '{"Peer":' + peer_map + ', "Peer":' + peer_map + '}',
        '{"Peer":{"test":{"TailscaleIPs":["192.0.2.1"],"Protocol":"wg-v1","Protocol":"wg-v1-ts-pqh-v1"}}}',
        '{"Peer":{"test":{"TailscaleIPs":["192.0.2.1"],"Protocol":"wg-v1-ts-pqh-v1","Protocol":"wg-v1-ts-pqh-v1"}}}',
        '{"Peer":' + peer_map + ', "Extra":[{"nested":{"key":1,"key":2}}]}',
    ):
        result = probe(peer_block, payload=payload)
        reject(result)
        assert result.stderr.splitlines()[0] == "Tailscale JSON producer=0 filter=1", result.stderr

    for peers in ({}, {"x": row, "y": row}, {"x": {"TailscaleIPs": [peer]}},
                  {"x": dict(row, Protocol="private-fixture-detail")}):
        result = probe(peer_block, payload=json.dumps({"Peer": peers}))
        assert result.returncode == 0 and not result.stderr
        assert result.stdout.splitlines()[3] == "protocol unavailable or unknown"
        assert "private-fixture-detail" not in result.stdout
    print(f"PASS {total} offline Tailscale, TLS setup and OpenSSL documentation cases")


def main():
    if not __debug__:
        sys.exit("Run documentation checks with Python assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--awk", default="awk", help="AWK executable and optional flags")
    options = shlex.split(parser.parse_args().awk)
    executable = shutil.which(options[0]) if options else None
    if not executable:
        parser.error("AWK executable is unavailable")
    engine = [str(Path(executable).resolve()), *options[1:]]
    candidate = (ROOT / "docs" / "validation.md").read_text()
    check_pipeline_status()
    check_ssh(candidate, engine)
    check_documentation(engine)
    check_network_blocks(candidate, engine)


if __name__ == "__main__":
    main()
