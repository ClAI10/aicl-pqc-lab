# Rollback and privacy

The validation commands inspect settings or open short-lived client connections. Algorithm overrides expire with the process. Direct probes generate network traffic and can refresh the peer path. A remote service can record ordinary connection metadata.

## Configuration changes and rollback

Persistent changes require explicit consent from the system owner. Inspection and one-shot validation can be completed without modifying policy or credentials.

**Earlier SSH customization.** If the owner wants to undo the earlier experiment, identify the lab-added KexAlgorithms entry in the applicable Host block of the user SSH config. Restore that entry’s prior value from a trusted pre-lab copy, or remove only the added directive if none existed. Preserve unrelated hosts, identities and includes. Leave the Apple-managed crypto policy in place. Re-run the effective-policy check for the same destination and compare against the pre-lab baseline. If that baseline is missing, record the resulting order as the current policy. Open a fresh connection when testing a restored policy.

**Other clients.** Stop the one-shot tests and resume using the usual client path. These checks require no changes to Tailscale policy, browser flags, Homebrew packages or system defaults.

**Evidence handling.** Keep only allowlisted fields such as tool version, algorithm, direct/relay classification, latency, verification outcome and process result. Do not attach raw screenshots, verbose traces, certificates, configuration files, shell history or status dumps. They can reveal device names, addresses, account identifiers, key material or session secrets. A public service name in a command is a test destination.

**Owner review before sharing.** Review every tracked file, staged diff and any commit identity/history before uploading. Confirm the intended GitHub owner and that the repository name is unused. Use the approved AiCl name and verified GitHub noreply for both author and committer through one-process overrides. The noreply address can link the future commit to the owner’s GitHub account. Keep the value out of documentation and logs. Inspect the actual commit metadata privately before any push. Start private. Verify hosted CI for that exact revision and obtain separate owner approval before public release.

## Hosted CI acceptance on the private repository

After an explicitly approved initial push, verify the intended owner and private visibility. The staged workflow runs automatically on push. Run the following read-only commands in the linked checkout using the GitHub CLI. The revision must be the owner-approved commit and its tree must match the reviewed staged tree.

```bash
gh repo view --json visibility --jq '.visibility'
revision=$(git rev-parse --verify HEAD)
git rev-parse 'HEAD^{tree}'
gh run list --workflow review.yml --event push --branch main --commit "$revision" \
  --json databaseId,headSha,status,conclusion
```

Require PRIVATE visibility and a run whose head SHA exactly matches the approved revision. For that run, inspect the job and named steps using its numeric run ID.

```bash
read -rp 'Matching run ID: ' run_id
gh run view "$run_id" --json headSha,status,conclusion,jobs \
  --jq '{headSha,status,conclusion,jobs:[.jobs[] | {name,conclusion,steps:[.steps[] | {name,conclusion}]}]}'
```

Record PASS only for a completed successful run with successful checkout, secret scan, Markdown lint and link-validation steps. A missing, skipped, cancelled, failed or wrong-revision run cannot satisfy the gate. Record the actual outcome and retain the repository’s private visibility until separate owner approval for public release.
