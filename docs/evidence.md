# Evidence register for AiCl PQC Lab V1.0.0

“Local check” means a read-only inspection performed while preparing V1. “Operator report” means a result supplied by the lab owner. Vendor documentation explains field meanings. It cannot establish what happened in a past session.

| ID | Question | Record and interpretation |
| --- | --- | --- |
| NET-1 | Did the Mac reach the iPhone directly? | Operator report, same LAN, 10 direct replies in 10 attempts. Ordered RTTs below. Direct routing can also occur across networks. The LAN context comes from the operator. |
| NET-2 | Did this peer show hybrid key exchange? | Operator reported the literal label `hybrid-pq`. Exact raw evidence not captured. Tailscale documents this label for peers using its hybrid handshake. Timings alone cannot identify it. |
| SSH-1 | What can this client offer? | Local check of the version and capability list below. Each algorithm is a possible offer. |
| SSH-2 | What did policy prioritize? | Local inspection of the Apple crypto.conf target and the user configuration found the directives excerpted below. The caret prepends to the client default list. Scope, include order and the first applicable value determine the effective policy for a destination. |
| SSH-3 | What happened with forced SNTRUP? | Operator reported a forced SNTRUP test against GitHub. Exact spelling/alias, selected-algorithm line and final authentication outcome were unavailable for review. |
| SSH-4 | What happened in the later GitHub test? | Operator reported a screenshot showing ML-KEM negotiation. Raw screenshot and authentication lines unavailable. Negotiation alone does not establish that GitHub accepted a user credential. |
| TLS-1 | What could Homebrew OpenSSL negotiate? | Local check found OpenSSL 4.1.0 and X25519MLKEM768 in the TLS 1.3 group list. |
| TLS-2 | What did the OpenSSL connection show? | Operator reported TLS 1.3, X25519MLKEM768 and certificate verification OK. Exact output, hostname verification, exit status and application response were not retained. |
| TLS-3 | Did the separate curl build agree? | Operator confirmed X25519MLKEM768. Local check found Homebrew curl 8.23.0 using OpenSSL/4.1.0. Group, certificate and HTTP completion from the original transfer cannot be independently checked. |
| WEB-1 | Did the browser test run? | Operator confirmed a successful test in Brave. Exact raw evidence not captured. Browser version, selected group and certificate fields remain unrecorded. |

## Live pre-release validation · 2026-12-06

These are separate fresh connections. Original operator reports above retain their original evidence level. The initial SSH, OpenSSL and curl attempts failed at DNS resolution in the restricted review environment. Tailscale initially could not load preferences. Retrying with approved access produced the following sanitized results.

| Probe | Sanitized observation | What the evidence supports |
| --- | --- | --- |
| Mac to unique online iOS peer under the same owner | Ping exit 0, 10 direct replies in 10 attempts. RTTs in ms: 1031, 116, 7, 853, 8, 38, 1136, 37, 128, 1146. | Direct connectivity during this sample. The LAN topology was not independently established. |
| Same Tailscale peer immediately after ping | Verbose status exit 0, peer row found, recognized `hybrid-pq` marker absent. | Current hybrid mode unconfirmed. The original operator report concerned a different observation. |
| GitHub SSH with `sntrup761x25519-sha512` | Selected exact name. Strict host verification failed. No received NEWKEYS, client authentication event or greeting. Exit 255. | Selection observed. Authenticated-session test failed. |
| GitHub SSH with `mlkem768x25519-sha256` | Same outcome with ML-KEM selected. Exit 255. | Selection observed. Authenticated-session test failed. |
| GitHub SSH with `sntrup761x25519-sha512@openssh.com` | Same outcome with vendor-suffixed wire name selected. Exit 255. | Selection observed. Authenticated-session test failed. |
| Homebrew OpenSSL, public Cloudflare homepage over HTTPS | TLS 1.3, selected group X25519MLKEM768 printed, connection established, verification OK, exit 0. | Fresh handshake completed with chain and hostname verification. |
| Homebrew curl, same public HTTPS origin | TLS 1.3 only, sole allowed group X25519MLKEM768, verification result 0, HTTP HEAD 200, exit 0. | Server-authenticated HTTPS exchange. Group inferred by constraint. |
| Brave | No independent repeat during pre-release review. | Original owner-reported browser test only. |

For TLS reproduction, enter the public service name `www.cloudflare.com` in the TLS procedure. This was a new public endpoint test. It does not establish the identity of the original endpoint or test a Cloudflare Tunnel. The SSH probes used the isolated profile and standard trust files. The failure does not diagnose the service's authenticity or the validity of the owner's account credentials. Existing trust data was left intact.

## Remediation observations · 2026-12-06

| Check | Same-run evidence | Interpretation |
| --- | --- | --- |
| SSH default trust | The isolated client reported an unknown Ed25519 host with strict checking enabled. All four standard user and system known-hosts files were absent. No changed-key or revocation warning appeared. | Missing host trust caused the reproduced failure. The client stopped before NEWKEYS. |
| SSH identity verification | The presented Ed25519 SHA-256 fingerprint matched GitHub’s official fingerprint. The public Ed25519 key independently retrieved from GitHub’s HTTPS metadata hashed to the same value. Only that verified record was supplied through a process-local KnownHostsCommand for the retries. | Strict host checking remained enabled. The existing trust-file locations were preserved. No enrollment or replacement was needed. |
| SSH key exchange | Separate retries selected `mlkem768x25519-sha256`, `sntrup761x25519-sha512` and `sntrup761x25519-sha512@openssh.com`. Each client sent and received NEWKEYS after host verification. | Three completed transport key exchanges. |
| SSH user authentication | Each pinned connection ended with public-key authentication denied and exit 255. Neither a successful client authentication event nor a service greeting was present. | No authenticated GitHub account session in these tests. |
| WireGuard traffic | A TSMP probe to the unique online, same-owner iOS peer received a reply (exit 0). The peer had a nonzero handshake timestamp and both receive and transmit counters advanced across the probe. | A working WireGuard session carried traffic. These observations do not establish whether it was newly negotiated during the probe. |
| WireGuard session protocol | After TSMP, the same peer’s JSON `Protocol` was `wg-v1-ts-pqh-v1` and the verbose peer status included `hybrid-pq`. | Direct evidence of the current hybrid session. The earlier path-only observation and historical operator report retain their original evidence levels. |

The SSH comparison used GitHub’s [official fingerprints](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints) and [public service metadata](https://api.github.com/meta). Tailscale defines the peer protocol as the current session protocol in its [versioned status schema](https://github.com/tailscale/tailscale/blob/v1.106.4/ipn/ipnstate/ipnstate.go).

## Remaining validation closure · 2026-12-06

| Test | Direct evidence | Result and scope |
| --- | --- | --- |
| SSH identity availability | For the GitHub destination, none of the effective IdentityFile paths pointed to a file. The configured agent listed no identities. The standard user SSH directory had no top-level public-key files, and GitHub returned an empty public authentication-key list for the signed-in account. | No existing usable account identity surfaced in those sources. The inspection did not search unrelated directories or hardware devices. |
| Strict SSH authentication retry | The presented Ed25519 host key matched GitHub’s verified pin. With ML-KEM selected by the single-group constraint and NEWKEYS received, the client offered zero public keys, logged no successful user authentication and received public-key denial (exit 255). | The client had no credential to present. Host verification and the earlier completed key exchanges remain valid. No key was generated, replaced, uploaded or deleted. |
| Independent Brave TLS | Installed Brave (bundle version `158.1.100.62`), temporary private profile, QUIC and cache disabled for this run. The main HTTPS document returned HTTP 200. Browser-reported fields: TLS 1.3, key exchange group X25519MLKEM768, security state secure. The request finished, with no disk-cache, prefetch-cache or service-worker response. | PASS for server-authenticated hybrid TLS in this browser session. The group came directly from the response’s security details. This supplies fresh evidence for a separate run. |
| Hosted CI preflight | The local repository has no commit or remote. A read-only lookup of the expected repository under the signed-in account returned HTTP 404. | BLOCKED for hosted execution. The response cannot distinguish a missing repository from one inaccessible to this account. The workflow and private-run acceptance procedure are prepared. |

The browser probe requested the public Cloudflare robots document through a private DevTools pipe and retained only the version, group, security state, completion and HTTP outcome. No browser profile, page content, headers, certificate or raw diagnostic trace is part of the release.

## Environment and provenance

Local review date: 2026-12-06 (Riyadh). The review host reported macOS 27.2.1 on arm64. OpenSSH, OpenSSL and curl versions appear below. The original network run dates, iPhone OS/build and architecture, Tailscale peer versions and Brave version were not recorded. Current Mac metadata describes this review only.

## Retained values

NET-1, transcribed milliseconds in probe order:

```text
69  14  129  8  36  23  20  17  27  127
```

Range 8–129 ms, arithmetic mean 47 ms, median 25 ms. Ten same-LAN samples describe this run only. There was no controlled comparison of hybrid and classical handshakes.

Local checks below retain only version strings, algorithm names and directive excerpts. The user directive is truncated after its first two entries. No raw configuration or session logs are included.

| Check | Redacted output or selected field |
| --- | --- |
| System SSH version | `OpenSSH_10.5p1, LibreSSL 3.3.6` |
| SSH capability list, selected entries | `mlkem768x25519-sha256`, `sntrup761x25519-sha512`, `sntrup761x25519-sha512@openssh.com` |
| Apple crypto.conf | `KexAlgorithms ^ecdh-sha2-nistp256` |
| User SSH preference, first two entries | `^mlkem768x25519-sha256,sntrup761x25519-sha512` |
| Effective GitHub SSH policy from an offline configuration query, selected positions | 1. `mlkem768x25519-sha256` · 2. `sntrup761x25519-sha512` · 4. `curve25519-sha256` · 6. `ecdh-sha2-nistp256` |
| Homebrew OpenSSL version and TLS group | `OpenSSL 4.1.0` · `X25519MLKEM768` |
| Homebrew curl version and TLS backend | `curl 8.23.0` · `OpenSSL/4.1.0` |

## What counts as a completed test?

* **Support** requires a local capability list. **Preference** requires the effective policy for the intended peer.
* **Selection** requires the chosen group from the live handshake or a successful fresh handshake constrained to exactly one supported group. An offer or configured group alone is insufficient.
* **Authenticated completion** needs evidence from the same connection. For GitHub SSH, pair selected KEX and trusted host-key checking with GitHub’s successful authentication greeting. For HTTPS, pair TLS version/group with successful chain and hostname checks. An HTTP response additionally establishes application-layer exchange. TLS server authentication says nothing about client login.

Sources: [Tailscale CLI](https://tailscale.com/docs/reference/tailscale-cli), [Tailscale connection types](https://tailscale.com/docs/reference/connection-types), [Tailscale PQC](https://tailscale.com/docs/concepts/post-quantum-cryptography), [OpenSSH configuration](https://man.openbsd.org/ssh_config.5), [GitHub SSH test](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection).
