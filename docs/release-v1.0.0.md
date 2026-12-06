# AiCl PQC Lab v1.0.0 release notes

**Prepared for owner review.** This first edition provides small, reproducible experiments for understanding hybrid key exchange in SSH, HTTPS and an overlay network. Start with the [offline quick start](../README.md) or compare the [validation procedures](validation.md) with the [evidence register](evidence.md).

## What this edition demonstrates

- A Mac's SSH client can support ML-KEM and SNTRUP, prefer both and retain classical alternatives. On fresh GitHub connections, three exact wire names were selected. Initial probes stopped at an unknown host key. Process-only verification against GitHub’s published Ed25519 key allowed all three exchanges to complete. GitHub denied account authentication on all three. A diagnostic retry found no usable local identity and offered zero public keys.
- Homebrew OpenSSL completed a TLS 1.3 handshake with X25519MLKEM768 and verified the public HTTPS server's certificate and DNS identity. A separate curl process restricted to the same group verified the server and received HTTP 200.
- Ten fresh Mac-to-iOS probes returned over a direct path. The path-only sample lacked a hybrid marker. A later TSMP reply and peer-scoped status identified a current hybrid WireGuard session. The original LAN measurements and original operator-reported marker remain separate observations.
- In a separate Brave session, the browser reported TLS 1.3 and X25519MLKEM768 for a secure, completed HTTP 200 document. The original browser test remains owner-reported. TLS client authentication, application login and performance comparisons remain outside the verified results.

Includes a threat model, sanitized evidence, rollback procedures, a contribution guide and local checks for secrets, Markdown and links. Licensed under MIT, copyright 2026 AiCl.

## Proposed GitHub metadata

| Field | Prepared value |
| --- | --- |
| Repository | `aicl-pqc-lab` |
| Description | Educational lab for reproducing and verifying hybrid post-quantum key exchange in SSH, TLS and secure networking. |
| Topics | `post-quantum-cryptography`, `cryptographic-agility`, `ml-kem`, `ssh`, `tls`, `secure-networking`, `security-education` |
| Initial commit subject | `Prepare AiCl PQC Lab v1.0.0` |
| Target tag | `v1.0.0` |

The first commit, private remote creation and initial push require explicit owner approval. Public publication requires a successful hosted CI run for the approved revision and a separate owner decision.
