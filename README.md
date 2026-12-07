# AiCl PQC Lab

AiCl PQC Lab is a practical, community-oriented security laboratory released under the MIT license. It explores post-quantum cryptography (PQC), infrastructure security, secure networking and cryptographic agility through small experiments that readers can repeat on systems they control.

**Lab question:** When a client supports hybrid key exchange, how can an observer tell whether a particular connection actually used it? Start with one local check, then follow the same question through SSH, TLS and a private overlay network. The examples name the clients used so that others can compare implementations.

## Quick start

On macOS, open Terminal and run these two offline commands with the system OpenSSH client. This first experiment needs no account, network connection, key or configuration change.

```bash
/usr/bin/ssh -V
/usr/bin/ssh -Q kex | awk '$0=="mlkem768x25519-sha256"'
```

The reviewed Mac reported OpenSSH 10.5p1 and printed `mlkem768x25519-sha256`. That line establishes client support. If the query succeeds but returns no matching line, record that outcome with the client version. To see the preference order or test a connection, follow the [validation procedures and prerequisites](docs/validation.md). For a first reading, see the [diagram, glossary and platform matrix](docs/field-guide.md).

See the [latest published release on GitHub](https://github.com/ClAI10/aicl-pqc-lab/releases/latest) for source archives and release notes, or browse the [change log](CHANGELOG.md).

## Historical v1.0.0 experiment results

| Experiment | Result | Evidence available |
| --- | --- | --- |
| Mac ↔ iOS over Tailscale | 10/10 direct path probes. A later TSMP probe traversed WireGuard. The peer then reported `wg-v1-ts-pqh-v1` and `hybrid-pq`. | The earlier path-only status sample lacked the marker. The original LAN run remains operator-reported. |
| OpenSSH 10.5p1 | ML-KEM and SNTRUP are supported and preferred for the tested destination, with classical options available. | Local capability and effective-policy checks. |
| GitHub SSH | Phase 4 verified GitHub’s host key, completed ML-KEM key exchange and authenticated the expected account with the dedicated Ed25519 key in one session. | Separate forced tests also authenticated with each SNTRUP wire name. Automatic fallback was not tested. Earlier authentication denials are recorded in the evidence register. |
| Homebrew OpenSSL 4.1.0 | Completed TLS 1.3 with X25519MLKEM768. Certificate and hostname verification succeeded. | Selected group printed by the client in the same run. |
| Homebrew curl | Completed a verified HTTPS request restricted to TLS 1.3 and X25519MLKEM768. HTTP 200. | Group inferred from the single-group constraint and successful fresh exchange. |
| Brave | The original test is owner-reported. The independent closure test and a clean Phase 5 repeat each observed TLS 1.3 and X25519MLKEM768. | In both later tests, Brave reported a secure, uncached document that completed with HTTP 200. The original run’s negotiated group and certificate result were not independently verified. |

The [evidence register](docs/evidence.md) gives the source and limits of each result. The [Phase 4 acceptance record](docs/phase-4-final-acceptance.md) gives the same-session SSH evidence. Ed25519 authenticates the account. Hybrid key exchange establishes transport keys. The [acceptance review](docs/acceptance.md) records the original v1.0.0 acceptance checks. Earlier PASS, BLOCKED and untested entries describe the dates and scopes of those historical reviews. These are client-side experiments. They do not establish production readiness, an independent audit or end-to-end quantum resistance.

## Repeating and extending the lab

- Use the [threat model and disclosure guidance](SECURITY.md) before collecting evidence.
- Consult the [rollback and privacy notes](docs/operations.md) if comparing an existing customization with its previous state.
- Submit sanitized observations using the [contribution guide](CONTRIBUTING.md). Failed and inconclusive runs are welcome.
- See the [proposed research](CHANGELOG.md), [historical notes for the original experiments](docs/release-v1.0.0.md) and [MIT license](LICENSE).
