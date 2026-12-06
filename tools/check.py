"""Small repository checks for this text-only lab. Run from the Git root."""
import argparse
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit


SECRET = re.compile(
    r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----"
    r"|\bgh[pousr]_[A-Za-z0-9]{30,}"
    r"|\bgithub_pat_[A-Za-z0-9_]{40,}"
    r"|\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"
    r"|\bxox[baprs]-[A-Za-z0-9-]{16,}"
    r"|\bssh-(?:ed25519|rsa) [A-Za-z0-9+/=]{32,}"
)
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
ROOT = Path.cwd()


def link_ok(path, target):
    url = urlsplit(target)
    if url.scheme or url.netloc:
        return (url.scheme == "https" and bool(url.hostname)
                and url.username is None and not re.search(r"\s", target))
    # V1 uses whole-file relative links. Reject unsupported fragments explicitly.
    local = (path.parent / url.path).resolve()
    return (bool(url.path) and not url.path.startswith("/") and not url.fragment
            and not url.query and local.is_relative_to(ROOT) and local.is_file())


def check(path, mode):
    if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
        yield 0, "unexpected symbolic link"
        return
    if not path.exists():  # Locally deleted tracked file
        return
    if mode != "secrets" and path.suffix != ".md":
        return
    if not path.is_file() or path.stat().st_size > 500_000:
        yield 0, "expected a small text file"
        return
    try:
        data = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        yield 0, "unexpected binary file"
        return
    if "\x00" in data:
        yield 0, "unexpected binary file"
        return
    fenced = False
    for number, line in enumerate(data.splitlines(), 1):
        if mode == "secrets":
            if SECRET.search(line):
                yield number, "possible key or token"
            continue
        if mode == "markdown":
            if number == 1 and not line.startswith("# "):
                yield number, "missing document title"
            if line.rstrip() != line:
                yield number, "trailing whitespace"
        if line.startswith("```"):
            fenced = not fenced
            continue
        if not fenced and mode == "links":
            for target in LINK.findall(line):
                try:
                    valid = link_ok(path, target)
                except ValueError:
                    valid = False
                if not valid:
                    yield number, "invalid or missing link target"
    if mode == "markdown" and (fenced or not data.endswith("\n")):
        yield 0, "unclosed code fence or missing final newline"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("secrets", "markdown", "links"))
    mode = parser.parse_args().mode
    names = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
    )
    failures = 0
    for name in names.decode().split("\0"):
        if name:
            for line, reason in check(Path(name), mode):
                print(f"{name!r} line {line}: {reason}")
                failures += 1
    print(f"{mode}: {failures} finding(s)")
    raise SystemExit(bool(failures))
