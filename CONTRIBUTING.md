# Contributing to AiCl PQC Lab

Useful contributions include a missing prerequisite, a correction to an algorithm name, a sanitized failure or a reproducible observation on another platform. Use endpoints you own or are authorized to test. Propose persistent configuration changes separately and obtain the system owner's explicit consent. Each experiment should work with existing tools or identify a missing prerequisite.

## Submit a reproducible observation

1. Identify the experiment and date. Record OS, architecture, client version and TLS backend where applicable. Mark unknown values explicitly.
2. State the question, prerequisite, exact command with generic placeholders and expected result. Identify the peer by role. Keep personal details and raw logs on the operator's side of the evidence boundary.
3. Record the observed allowlisted fields and process status. Classify the source as direct or operator-reported. Distinguish capability, preference, selection, handshake completion and authentication. For a failure, give the first failing step, the sanitized symptom, what you tried and whether the retry changed the result.
4. Review the diff and the [security policy](SECURITY.md). Run the checks below from the repository root before proposing the change. Refer sensitive findings to the owner privately.

```bash
python3 tools/check.py secrets
python3 tools/check.py history
python3 tools/check.py markdown
python3 tools/check.py links
python3 tools/check-doc-examples.py
```

These checks use Git and Python 3.9+ with its standard library. The documentation test also uses Bash and AWK. It runs synthetic protocol examples without network access or credentials. They inspect the current checkout, including visible untracked files, and never install tools. The link check resolves local inline Markdown targets and checks the syntax of HTTPS references. External reachability is reviewed separately. Submit a focused change with the sanitized observation and its limitations.

## History and identity checks

Use a full checkout for the history check. It verifies Git object integrity and scans objects reachable from local refs, including commit and annotated tag messages, tree listings and historical file contents. A shallow checkout or unreadable object fails the check. Findings identify an object for private inspection. The scanner recognizes selected credential formats. Review staged content and commit metadata separately before pushing.

For AiCl maintainer commits, the author and committer must match the approved AiCl noreply identity on the original corrective commit. From this repository, run this check in the same shell and environment used for the commit. It prints only the result.

```bash
(
  expected=$(git show -s --format='%an <%ae>' f910af3e50a2767aa9f71789b56a867d1f511b9a) || exit 1
  for role in GIT_AUTHOR_IDENT GIT_COMMITTER_IDENT; do
    actual=$(git var "$role") || exit 1
    [[ ${actual%>*}">" == "$expected" ]] || { echo "Identity mismatch" >&2; exit 1; }
  done
  echo "Local identities match"
)
```

Privately inspect both identity fields on the resulting commit before pushing. GitHub web merges select their own identity. Before confirming, verify the displayed author address is the approved GitHub noreply address. If the interface cannot confirm that address, stop before submitting. Use a repository-approved merge path that can establish both identities in advance, or obtain a specific owner decision. Keep the required checks and branch rules active. After merging, inspect the resulting metadata before tagging a release.
