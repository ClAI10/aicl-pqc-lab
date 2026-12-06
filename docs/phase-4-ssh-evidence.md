# Phase 4 · GitHub SSH authentication

Validation date: 2026-12-06. This supplement preserves the earlier transport and user-authentication observations in the [evidence register](evidence.md) and [acceptance review](acceptance.md).

| Check | Result | Sanitized evidence |
| --- | --- | --- |
| Local credential and permissions | PASS | Dedicated Ed25519 key. Owner verified. Directory mode 700, private and public file modes 600. The creation checkpoint rejected an empty passphrase. |
| Agent signing | PASS | A fresh local agent sign-and-verify challenge for the dedicated public key succeeded. |
| macOS Keychain | PARTIAL | The creation checkpoint recorded a successful Apple Keychain integration command. The owner confirmed saving the passphrase. A later metadata-only lookup did not independently confirm the entry. |
| Effective SSH policy | PASS | ML-KEM first and SNTRUP second. |
| Account and public key registration | BLOCKED | The signed-in account matched the authorized target. The dedicated fingerprint was absent from the public authentication-key inventory. The CLI registration endpoint returned HTTP 404. |
| Registered fingerprint and authenticated hybrid session | BLOCKED | A prior strictly verified transport probe remains in the historical evidence. Phase 4 requires a registered fingerprint match, strict host validation, a hybrid group, both NEWKEYS messages and public-key login for the expected account on the same connection. |

No key bytes, fingerprints, account identifiers, personal paths or raw SSH output are included. [GitHub SSH key registration API](https://docs.github.com/en/rest/users/keys)
