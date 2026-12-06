# Security policy and threat model

## Reporting

For this local review, send a sanitized description directly to the repository owner through the private channel already in use. After publication, use GitHub private vulnerability reporting only if the repository offers it. If a private reporting route is unavailable, ask the owner for one without disclosing the finding publicly. Include the affected version, prerequisite, expected behavior and impact. Never attach credentials or raw transcripts.

## Assets and trust boundaries

The operator controls client configuration, trust anchors, credentials and permission to contact a peer. Each remote peer controls its protocol responses. Test tools observe connection state locally. Only selected fields enter the evidence register. A future contributor can propose files and workflow changes. The owner controls merge, license and release decisions.

| Threat or failure | Control in V1.0.0 | Remaining limitation |
| --- | --- | --- |
| A passive observer records encrypted traffic for possible later decryption | Inspect the selected hybrid group for the connection being studied | Classical fallback, endpoint compromise and metadata exposure remain possible. |
| A network intermediary impersonates the peer | SSH uses an existing trusted host key. TLS probes check the certificate chain and intended DNS identity. | Local trust stores and endpoint integrity are prerequisites. |
| A diagnostic or peer response reveals identifiers | Filter to specific algorithm, status and timing fields. Exclude screenshots, keys, certificates and raw logs. | Human review remains necessary. Simple pattern scans cannot identify every sensitive value. |
| An operator mistakes preference or early negotiation for success | Record handshake completion and identity checks from the same connection. Retain failures and missing evidence. | Historical operator reports have limited provenance. |
| Untrusted SSH configuration invokes a local command during inspection | Use the isolated configuration comparison for unfamiliar profiles. Review a trusted profile before evaluating it. | The owner is responsible for local configuration and trust anchors. |
| An untrusted contribution runs code in CI | Use a hosted ephemeral runner, read-only contents permission, no supplied secrets, pinned checkout and no persisted checkout credentials. Review workflow and checker edits before merging. | Proposed code executes on the runner. The runner image and bundled tooling may change. |

## CI dependency review

The only external action is GitHub's checkout. The workflow pins the full commit for v7.0.1, requests a single checkout, and turns credential persistence off. It uses ordinary push and pull-request events. It does not grant write permissions, use privileged PR triggers, install packages or upload artifacts. For a pin update, inspect the upstream commit, action metadata, runtime and release changes before replacement. [Pinned upstream commit](https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1) · [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use)

## Operating limits

Run live probes only against authorized peers. Keep existing keys, host-key verification and certificate verification in place. Obtain explicit system-owner consent before persistent changes. The lab does not evaluate production controls, signature migration, server configuration or the security of vendor implementations. See [validation](docs/validation.md) and [rollback](docs/operations.md).
