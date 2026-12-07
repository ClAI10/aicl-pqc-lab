# Change log

## v1.0.2

- The Tailscale and OpenSSL examples now emit evidence only after the command and all filters succeed. The Tailscale parser rejects duplicate JSON keys at any depth. Offline tests cover command and filter failures, partial output and malformed peer status.
- The repository checks now scan reachable Git objects for common secrets. The contribution guide documents how maintainers verify commit and merge identities.

## [v1.0.1](https://github.com/ClAI10/aicl-pqc-lab/releases/tag/v1.0.1) — 2026-12-07

- Fixed the SSH evidence filter and added regression coverage for LF, CRLF and filter failures.

## [v1.0.0](https://github.com/ClAI10/aicl-pqc-lab/releases/tag/v1.0.0) — 2026-12-06

- Documented offline OpenSSH and Homebrew TLS capability checks, effective SSH preferences and the owner-reported Mac/iPhone, SSH, TLS and browser experiments.
- Added a read-only quick start, evidence register, validation procedures, threat model, rollback guidance and local documentation checks.
- Added [historical pre-release validation results and release notes](docs/release-v1.0.0.md), prepared GitHub Actions checks and adopted the owner-approved MIT license.

## Proposed research beyond V1.0.0

| Research area | Question to investigate |
| --- | --- |
| Post-quantum NGINX TLS and Cloudflare Tunnel PQC | Which hop negotiates which group, and how can an observer validate each hop separately? |
| Linux and Windows validation | How do client builds, trust stores and policy precedence change reproducibility? |
| Cryptographic inventory and migration strategies | How can an operator inventory algorithms, stage preference changes and measure fallback before retiring classical options? |
| Post-quantum digital signatures and hybrid PKI | How do ML-DSA and SLH-DSA affect certificate size, trust paths and compatibility? |
| Performance benchmarking | How do controlled repeated trials compare handshake cost across groups, with resumption and network conditions accounted for? |

These entries are proposals for future experiments. V1.0.0 contains no implementations or results for them.
