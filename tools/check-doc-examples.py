#!/usr/bin/env python3
"""Exercise documentation examples with offline synthetic fixtures."""
import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASH = ("/bin/bash", "--noprofile", "--norc")
GROUPS = ("sntrup761x25519-sha512", "mlkem768x25519-sha256",
          "sntrup761x25519-sha512@openssh.com")
TRUST = "debug1: Host 'github.com' is known and matches the ED25519 host key."
SENT = "debug1: SSH2_MSG_NEWKEYS sent"
RECEIVED = "debug1: SSH2_MSG_NEWKEYS received"
AUTH = 'Authenticated to github.com using "publickey".'
GREETING = "Hi synthetic-account! You've successfully authenticated, but GitHub does not provide shell access."
OK = "GitHub account authenticated"
FIXTURE_SHELL = r'''
fixture_ssh() {
    local argument
    if (( require_pin )); then
        for argument; do
            if [[ $argument == "KnownHostsCommand=/bin/echo github.com synthetic" ]]; then
                printf '%s' "$fixture"
                return "$fixture_exit"
            fi
        done
        return 99
    fi
    printf '%s' "$fixture"
    return "$fixture_exit"
}
awk() { command "${awk_command[@]}" "$@"; }
trust_options=()
if (( require_pin )); then
    trust_options=(-o "KnownHostsCommand=/bin/echo github.com synthetic")
fi
'''


def blocks(text):
    return re.findall(r"^\x60\x60\x60bash\n(.*?)^\x60\x60\x60[ \t]*$", text, re.M | re.S)


def ssh_block(text):
    section = text.split("## 2. GitHub SSH", 1)[1].split("### Optional process-only", 1)[0]
    [block] = blocks(section)
    assert block.count("/usr/bin/ssh") == 1, "expected a single SSH command to stub"
    assert "-o StrictHostKeyChecking=yes" in block
    assert "-o UpdateHostKeys=no" in block
    return block.replace("/usr/bin/ssh", "fixture_ssh", 1)


def marker(group):
    return "debug1: kex: algorithm: " + group


def run_shell(script, strict=True):
    flags = ("-euo", "pipefail") if strict else ()
    with tempfile.TemporaryDirectory() as temp:
        # Use shell built-ins and the explicitly resolved AWK executable only.
        env = {"HOME": temp, "PATH": temp, "LC_ALL": "C"}
        return subprocess.run(
            [*BASH, *flags, "-c", script], cwd=temp, env=env, text=True,
            capture_output=True, timeout=8,
        )


def test_block(block, fixture, ssh_exit, engine, override="", require_pin=False):
    assignments = (
        f"fixture={shlex.quote(fixture)}\nfixture_exit={ssh_exit}\n"
        f"require_pin={int(require_pin)}\nawk_command=({shlex.join(engine)})\n"
    )
    return run_shell(assignments + FIXTURE_SHELL + override + "\n" + block)


def check_pipeline_status():
    # The old example printed the producer status and let printf determine
    # the block status. Capture both statuses immediately for comparison.
    pipeline = "(exit 1) | (exit 2)\n"
    legacy = run_shell(pipeline + r'''printf 'ssh exit %s\n' "${PIPESTATUS[0]}"''', strict=False)
    actual = run_shell(pipeline + r'''parts=("${PIPESTATUS[@]}")
printf '%s %s\n' "${parts[0]}" "${parts[1]}"''', strict=False)
    assert (legacy.returncode, legacy.stdout) == (0, "ssh exit 1\n")
    assert (actual.returncode, actual.stdout) == (0, "1 2\n")
    print("PASS Bash status control: producer=1, filter=2, legacy block=0")


def check_ssh(candidate, engine):
    corrected = ssh_block(candidate)
    good = [marker(GROUPS[1]), TRUST, SENT, RECEIVED, AUTH, GREETING]
    scenarios = []
    for group in GROUPS:
        scenarios.append(("positive " + group,[marker(group),TRUST,SENT,RECEIVED,AUTH,GREETING],1,group,True,True,True))
    scenarios += [
        ("selection only", [good[0]], 255, GROUPS[1], False, False, False),
        ("unknown algorithm", [marker("curve25519-sha256"), *good[1:]], 1, None, False, False, False),
        ("missing host confirmation", [good[0], *good[2:]], 1, GROUPS[1], False, False, False),
        ("different verified host", [good[0], TRUST.replace("github.com", "example.test"), *good[2:]], 1, GROUPS[1], False, False, False),
        ("missing NEWKEYS sent", [*good[:2], *good[3:]], 1, GROUPS[1], False, False, False),
        ("missing NEWKEYS received", [*good[:3], *good[4:]], 1, GROUPS[1], True, False, False),
        ("greeting only after transport", [*good[:4], GREETING], 1, GROUPS[1], True, True, False),
        ("authentication event only", good[:-1], 1, GROUPS[1], True, True, False),
        ("password instead of public key", [*good[:4], AUTH.replace("publickey","password"),GREETING], 1, GROUPS[1], True, True, False),
        ("unrelated greeting substring", [*good[:5],"banner: "+GREETING], 1, GROUPS[1], True, True, False),
        ("out-of-order greeting", [*good[:4],GREETING,AUTH], 1, GROUPS[1], True, True, False),
        ("host failure and apparent success", [*good,"Host key verification failed."], 1, GROUPS[1], False, False, False),
        ("revoked host and apparent success", [*good,"WARNING: REVOKED HOST KEY DETECTED!"], 1, GROUPS[1], False, False, False),
        ("changed host and apparent success", [*good,"WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!"], 1, GROUPS[1], False, False, False),
        ("SSH exit 255 despite complete markers", good, 255, GROUPS[1], True, True, False),
        ("SSH exit 0 despite complete markers", good, 0, GROUPS[1], True, True, False),
    ]
    total = 0
    for endline in ("\n", "\r\n"):
        for name, lines, exit_code, group, sent, received, success in scenarios:
            fixture = endline.join(lines) + endline
            result = test_block(corrected, fixture, exit_code, engine)
            assert result.returncode == 0 and not result.stderr, (name, result.returncode, result.stderr)
            shown = result.stdout.splitlines()
            expected = [f"Selected {group}"] if group else []
            assert [line for line in shown if line.startswith("Selected ")] == expected, name
            assert shown.count("NEWKEYS sent") == int(sent), name
            assert shown.count("NEWKEYS received") == int(received), name
            assert shown.count(OK) == int(success), name
            assert shown.count(f"ssh exit {exit_code}") == len(GROUPS), name
            assert not any("synthetic-account" in line for line in shown), name
            total += 1
    assert total == 38

    fixture = "\n".join([marker(GROUPS[0]), *good[1:]]) + "\n"
    assert corrected.count('sub(/\\r$/, "")') == 1
    bad_syntax = corrected.replace('sub(/\\r$/, "")', 'sub(/\\r$/, )', 1)
    partial_filter = 'awk() { printf "GitHub account authenticated\\n"; return 2; }'
    for block, override in ((bad_syntax, ""), (corrected, partial_filter)):
        result = test_block(block, fixture, 1, engine, override)
        assert result.returncode == 2 and "SSH evidence filter failed" in result.stderr
        assert result.stdout.splitlines() == ["Requested " + GROUPS[0]]
    pin = test_block(corrected, fixture, 1, engine, require_pin=True)
    assert pin.returncode == 0 and not pin.stderr and pin.stdout.splitlines().count(OK) == 1
    print(f"PASS {total} LF/CRLF cases, two AWK failure controls, and host pin argument preservation")


def check_documentation(engine):
    shell_count = awk_count = 0
    documents = [*sorted(ROOT.glob("*.md")), *sorted((ROOT / "docs").rglob("*.md"))]
    for path in documents:
        for block in blocks(path.read_text()):
            result = subprocess.run([*BASH, "-n"], input=block, text=True, capture_output=True, timeout=8)
            assert result.returncode == 0, (path.relative_to(ROOT), result.stderr)
            shell_count += 1
            for program in re.findall(r"\bawk(?:\s+-v\s+[\w_]+=(?:\"[^\"]*\"|\S+))*\s+'([^']*)'", block):
                result = subprocess.run(
                    [*engine, "-v", "group=mlkem768x25519-sha256", "-v", "ssh_exit=1",
                     "-v", "peer=synthetic", program],
                    input="synthetic input\n", text=True, capture_output=True, timeout=8,
                )
                assert result.returncode == 0 and not result.stderr, (path.relative_to(ROOT), result.stderr)
                awk_count += 1
    assert shell_count >= 1 and awk_count >= 1, "no shell or AWK examples exercised"
    print(f"PASS {shell_count} Bash blocks and {awk_count} AWK programs")


def check_adjacent_examples(candidate, engine):
    tailscale = candidate.split("## 3. Tailscale", 1)[1].split("## 4. Homebrew", 1)[0]
    [json_probe] = re.findall(r"python3 -c '([^']+)'", tailscale)
    compile(json_probe, "Tailscale JSON example", "exec")
    peer = "192.0.2.1"
    healthy = {"Peer": {"test": {"TailscaleIPs": [peer], "Protocol": "wg-v1-ts-pqh-v1"}}}
    for payload, expected, status in (
        (json.dumps(healthy), "protocol wg-v1-ts-pqh-v1", 0),
        ('{"Peer":{}}', "protocol unavailable or unknown", 0),
        ("broken JSON", "Peer status unavailable", 1),
    ):
        result = subprocess.run(
            [sys.executable, "-c", json_probe], input=payload, env={"PEER": peer},
            capture_output=True, text=True, timeout=8,
        )
        assert result.returncode == status and (result.stdout + result.stderr).strip() == expected
    for start, text, payload, expected in (
        ("awk '/^pong", tailscale,
         "pong from synthetic via 192.0.2.1:123 in 12ms\n", "1 direct 12 ms"),
        ("awk '/^CONNECTION ESTABLISHED", candidate,
         "CONNECTION ESTABLISHED\nProtocol version: TLSv1.3\nVerification: OK\n",
         "CONNECTION ESTABLISHED\nProtocol version: TLSv1.3\nVerification: OK"),
    ):
        program = start.split("'", 1)[1] + text.split(start, 1)[1].split("'", 1)[0]
        result = subprocess.run([*engine, program], input=payload, capture_output=True, text=True, timeout=8)
        assert result.returncode == 0 and result.stdout.strip() == expected and not result.stderr
    print("PASS three Tailscale JSON cases and two Tailscale/OpenSSL AWK smoke cases")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--awk", default="awk", help="AWK executable and optional flags")
    options = shlex.split(parser.parse_args().awk)
    executable = shutil.which(options[0]) if options else None
    if not executable:
        parser.error("AWK executable is unavailable")
    engine = [str(Path(executable).resolve()), *options[1:]]
    candidate = (ROOT / "docs" / "validation.md").read_text()
    check_pipeline_status()
    check_ssh(candidate, engine)
    check_documentation(engine)
    check_adjacent_examples(candidate, engine)


if __name__ == "__main__":
    main()
