# AiCl PQC Lab V1.0.0 acceptance review

Review date: 2026-12-06. Scope: the local repository, documentation checks and read-only Mac client inspection and fresh network probes. PASS means the stated check met its criterion. PARTIAL means only part could be established. FAIL means an attempted check missed its criterion. NOT TESTED means the check was not run. BLOCKED identifies a missing prerequisite for completing the check.

| Check | Result | Evidence and boundary |
| --- | --- | --- |
| Community documentation | PASS | Read the quick start, protocol steps, platform matrix, evidence, rollback and proposed research. Historical measurements and attribution were preserved. |
| Offline reproducibility | PASS | Re-ran the quick start, effective and isolated SSH policy queries, OpenSSL version/group list and curl backend check on macOS arm64. Values matched the evidence register. |
| Security and privacy of release files | PASS | Reviewed files intended for sharing. Matched algorithm fields and timings contain no operator identifiers. Secret-pattern scan and manual inspection found no credentials or raw captures. Scope is the reviewed snapshot. |
| Validation procedure review | PASS | Checked shell syntax and SSH/TLS verification controls. Tightened the Tailscale status filter to read the hybrid marker from the status column and added the status command exit code. The GitHub authentication marker requires both the local authentication event and the service greeting. Synthetic inputs exercised these filters. Disabled inherited TLS key logging for the two CLI probes. |
| Tailscale CLI prerequisite | PASS on retry | Initial version check failed to load preferences (exit 1). A version-only retry with normal preference access returned 1.106.4. This establishes the review Mac client version only. |
| Historical network results | PARTIAL | Ten operator-supplied RTTs give mean 47 ms and median 25 ms. The exact Tailscale status, GitHub authenticated greeting, TLS identity checks and browser group were unavailable for retrospective confirmation. |
| Fresh Tailscale direct route | PASS | Ten direct replies from the same-owner iOS peer. The ten RTTs are retained in the evidence register. |
| Earlier path-only Tailscale status | PARTIAL | Matching peer row available, recognized hybrid marker absent. |
| Fresh GitHub SSH selection | PASS | The isolated SSH client selected the exact requested wire name in each of three separate connections. |
| Earlier GitHub SSH default trust check | FAIL | Strict host verification failed on all three probes, exit 255. No client receipt of NEWKEYS or account authentication was observed. Only a trusted out-of-band host identity check should inform any future owner-directed trust change. |
| Tailscale WireGuard session and protocol | PASS | The same-owner iOS peer answered TSMP, both traffic counters advanced, the peer had a handshake timestamp, its current protocol was `wg-v1-ts-pqh-v1` and verbose status reported `hybrid-pq`. |
| GitHub SSH host identity | PASS | The isolated profile had no user or system default trust files. The presented Ed25519 fingerprint matched the official GitHub reference. A process-only, independently verified host record satisfied strict checking. |
| GitHub SSH transport key exchange | PASS | With the verified pin, all three exact KEX names were selected, followed by NEWKEYS sent and received. |
| GitHub SSH account session | FAIL | All three pinned connections ended with public-key authentication denied, exit 255. No successful authentication event or GitHub greeting. |
| Fresh OpenSSL and curl | PASS | OpenSSL printed the group and completed a server-authenticated TLS 1.3 handshake. curl completed a verified, single-group HTTPS HEAD request with HTTP 200. |
| Independent Brave validation in earlier review | NOT TESTED | The historical browser result remains owner-reported. |
| Independent Brave closure run | PASS | The installed browser reported TLS 1.3, X25519MLKEM768 and a secure connection for an uncached main document that completed with HTTP 200. |
| GitHub SSH diagnostic closure | FAIL | Strict host verification passed. The client offered zero public keys. No effective identity file existed, the agent was empty, and the account exposed no registered SSH authentication key. |
| Local CI checks | PASS | Executed the three repository checks locally. Synthetic negative controls detected a token-shaped string, malformed Markdown and a broken local link. |
| References | PASS | Resolved the internal documentation links and opened the public documentation, standards, licensing and action references. CI checks the structure of external links offline. |
| GitHub Actions hosted run | BLOCKED | Previously untested. The scoped repository lookup returned 404. No approved commit has been pushed. Local checks passed and the exact-revision hosted acceptance procedure is prepared. |
| MIT license | PASS | Owner confirmed the copyright attribution as AiCl. Full MIT terms and the 2026 notice are staged. |
| Default commit privacy | FAIL | Effective author and committer identities did not match the project-only privacy profile. Identifying values were suppressed. |
| Earlier project-only metadata preview | PASS | A process-only dry run and effective-identity checks used AiCl for both roles and a reserved non-deliverable address. The default Git configuration was preserved. Actual commit headers must be checked before the private push. |
| Owner-approved GitHub noreply metadata preview | PASS | GitHub returned the exact noreply address on a commit attributed to the signed-in account. Both effective identity fields matched AiCl and that address in a process-only preview. An account-linked address reveals account association in future commit headers. |
| Staged snapshot | PASS | All 14 indexed entries are regular text files. Compared staged bytes to the checked files, checked whitespace, parsed shell blocks and validated the workflow structure. |
| Publication readiness | PARTIAL | The staged tree is ready for owner review. Commit, private remote and push need approval. Public release needs successful hosted CI on the same revision and separate approval. |

This table records earlier checkpoints, including the historical SSH failures and the originally blocked hosted workflow. The [Phase 4 acceptance record](phase-4-final-acceptance.md) documents the later successful account sessions, including the ML-KEM connection under strict host verification. The Phase 5 private push earned a hosted CI pass. Hosted checks cover repository contents. The original owner-reported Brave test remains distinct from the later directly observed closure run and clean Phase 5 repeat.
