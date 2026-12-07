# Contributing to AiCl PQC Lab

Useful contributions include a missing prerequisite, a correction to an algorithm name, a sanitized failure or a reproducible observation on another platform. Use endpoints you own or are authorized to test. Propose persistent configuration changes separately and obtain the system owner's explicit consent. Each experiment should work with existing tools or identify a missing prerequisite.

## Submit a reproducible observation

1. Identify the experiment and date. Record OS, architecture, client version and TLS backend where applicable. Mark unknown values explicitly.
2. State the question, prerequisite, exact command with generic placeholders and expected result. Identify the peer by role. Keep personal details and raw logs on the operator's side of the evidence boundary.
3. Record the observed allowlisted fields and process status. Classify the source as direct or operator-reported. Distinguish capability, preference, selection, handshake completion and authentication. For a failure, give the first failing step, the sanitized symptom, what you tried and whether the retry changed the result.
4. Review the diff and the [security policy](SECURITY.md). Run the checks below from the repository root before proposing the change. Refer sensitive findings to the owner privately.

```bash
python3 tools/check.py secrets
python3 tools/check.py markdown
python3 tools/check.py links
python3 tools/check-doc-examples.py
```

These checks use Git and Python 3.9+ with its standard library. The documentation test also uses Bash and AWK. It runs synthetic protocol examples without network access or credentials. They inspect the current checkout, including visible untracked files, and never install tools. The link check resolves local inline Markdown targets and checks the syntax of HTTPS references. External reachability is reviewed separately. When the owner opens the project to submissions, submit a focused change with the sanitized observation and its limitations.
