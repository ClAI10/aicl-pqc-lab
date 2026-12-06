# AiCl PQC Lab v1.0.0 release notes

**Prepared for owner review.** This first edition provides small, reproducible experiments for understanding hybrid key exchange in SSH, HTTPS and an overlay network. Start with the [offline quick start](../README.md) or compare the [validation procedures](validation.md) with the [evidence register](evidence.md).

## What this edition demonstrates

- Phase 4 verified GitHub’s host identity and completed ML-KEM key exchange and account authentication in the same SSH session. The dedicated Ed25519 key provides classical account authentication. Hybrid ML-KEM or SNTRUP establishes transport keys. Separate forced probes authenticated with both SNTRUP wire names. Automatic fallback remains untested. Initial host-verification failure, later account denials and the zero-key diagnostic are preserved in the [evidence register](evidence.md). The [Phase 4 acceptance record](phase-4-final-acceptance.md) documents the successful runs.
- Homebrew OpenSSL completed a TLS 1.3 handshake with X25519MLKEM768 and verified the public HTTPS server's certificate and DNS identity. A separate curl process restricted to the same group verified the server and received HTTP 200.
- Ten fresh Mac-to-iOS probes returned over a direct path. The path-only sample lacked a hybrid marker. A later TSMP reply and peer-scoped status identified a current hybrid WireGuard session. The original LAN measurements and original operator-reported marker remain separate observations.
- The original Brave test remains owner-reported. In the later independent closure run and the clean Phase 5 repeat, Brave reported TLS 1.3 and X25519MLKEM768 for an uncached, secure document that completed with HTTP 200. The original browser run’s negotiated group and certificate result were not independently verified. TLS client authentication, application login and performance comparisons remain outside the verified results.

Includes a threat model, sanitized evidence, rollback procedures, a contribution guide and local checks for secrets, Markdown and links. Licensed under MIT, copyright 2026 AiCl.

## Proposed GitHub metadata

| Field | Prepared value |
| --- | --- |
| Repository | `aicl-pqc-lab` |
| Description | Educational lab for reproducing and verifying hybrid post-quantum key exchange in SSH, TLS and secure networking. |
| Topics | `post-quantum-cryptography`, `cryptographic-agility`, `ml-kem`, `ssh`, `tls`, `secure-networking`, `security-education` |
| Initial commit subject | `Prepare AiCl PQC Lab v1.0.0` |
| Target tag | `v1.0.0` |

The initial candidate was pushed privately and passed hosted repository checks. Public release remains on hold pending independent architecture review and separate owner approval. Hosted checks validate repository contents. Live protocol observations are documented separately.
