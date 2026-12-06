# Phase 4 final acceptance · GitHub SSH

**PASS · 2026-12-06 (Riyadh).** This entry follows the [blocked registration checkpoint](phase-4-ssh-evidence.md) and preserves the original [evidence register](evidence.md). It records tests after the owner manually registered the dedicated Ed25519 authentication public key.

| Check | Result | Sanitized observation |
| --- | --- | --- |
| Dedicated identity | PASS | Local owner and modes 700 for the directory and 600 for both key files. The agent passed a sign-and-verify challenge against the dedicated public key. |
| Registered fingerprint | PASS | The local Ed25519 SHA-256 fingerprint matched a key listed in the expected GitHub account's authentication-key inventory. |
| ML-KEM with effective preferences | PASS | The configured preference order still starts with ML-KEM and SNTRUP. A fresh connection replaying that order selected `mlkem768x25519-sha256`, sent and received NEWKEYS, and authenticated the expected account using the dedicated key after strict host verification. |
| SNTRUP compatibility | PASS | Separate single-algorithm probes selected `sntrup761x25519-sha512` and `sntrup761x25519-sha512@openssh.com`. Both completed NEWKEYS and authenticated the expected account with the dedicated key under strict host verification. This shows compatibility when constrained to either name. Automatic fallback on a peer without ML-KEM was outside these probes. |
| macOS Keychain | PASS | A separate ML-KEM probe disabled agent use and passphrase prompts for that process. Apple OpenSSH reported using the passphrase from Keychain. The client sent and received NEWKEYS and authenticated the expected account using the dedicated key. The earlier generic metadata lookup remains recorded as PARTIAL in its original checkpoint. |
| Release integrity | PASS | The staged tree preserves all earlier entries. The added evidence uses allowlisted technical outcomes. Local checks and both proposed Git identity fields were revalidated. |
| Phase 5 | BLOCKED | Pending owner approval for the private repository and hosted CI. |

For each GitHub authentication probe, the client checked the presented host key against the independently matched official Ed25519 pin and observed the expected account greeting with the service's normal exit 1. Authentication establishes account access to the SSH service. Repository authorization was outside these probes. Ed25519 account authentication and hybrid transport key exchange serve different purposes. [GitHub SSH fingerprints](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints) · [GitHub SSH test](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection)
