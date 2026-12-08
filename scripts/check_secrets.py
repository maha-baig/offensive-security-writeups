#!/usr/bin/env python3
"""Stop flags, passwords, keys and identifying metadata from being published.

Usage:
    python scripts/check_secrets.py              # scan every file in the repo
    python scripts/check_secrets.py FILE [...]   # scan only these files (the pre-commit hook does this)

Exit code 1 if any ERROR is found; WARN lines are printed but do not fail the check.

A reviewed false positive can be silenced by putting the text `secret-scan: allow`
on the same line, for example inside an HTML comment:
    <!-- secret-scan: allow (public default credential, documented by the vendor) -->

Matched values are masked in the output, so CI logs never repeat the secret.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ALLOW_MARKER = "secret-scan: allow"

TEXT_EXTENSIONS = {
    ".md", ".markdown", ".txt", ".py", ".sh", ".ps1", ".yml", ".yaml", ".json",
    ".html", ".htm", ".csv", ".log", ".conf", ".cfg", ".ini", ".xml", ".js", ".sql", "",
}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv"}


@dataclass(frozen=True)
class Rule:
    name: str
    level: str  # "ERROR" or "WARN"
    pattern: re.Pattern
    why: str


RULES = [
    Rule("ctf-flag", "ERROR",
         re.compile(r"\b(?:HTB|THM|picoCTF|flag|FLAG|CTF)\{[^}\s]{4,}\}"),
         "looks like a CTF/platform flag"),
    Rule("hex32", "ERROR",
         re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{32}(?![0-9a-fA-F])"),
         "32 hex characters: an HTB flag, or an MD5/NTLM hash"),
    Rule("bandit-style-password", "ERROR",
         re.compile(r"(?<![A-Za-z0-9])(?=[A-Za-z0-9]*[A-Z])(?=[A-Za-z0-9]*[a-z])(?=[A-Za-z0-9]*[0-9])"
                    r"[A-Za-z0-9]{32}(?![A-Za-z0-9])"),
         "32 mixed-case alphanumerics: looks like an OverTheWire level password"),
    Rule("private-key", "ERROR",
         re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"),
         "private key block"),
    Rule("unix-crypt-hash", "ERROR",
         re.compile(r"\$(?:1|2[abxy]?|5|6|y|7)\$[^\s:$]{1,64}\$[./A-Za-z0-9]{8,}"),
         "Unix password hash (shadow format)"),
    Rule("jwt", "ERROR",
         re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]*"),
         "JSON Web Token: mask the signature or mark it as a reviewed lab token"),
    Rule("aws-access-key", "ERROR", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), "AWS access key"),
    Rule("github-token", "ERROR", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"), "GitHub token"),
    Rule("password-assignment", "WARN",
         re.compile(r"(?i)\b(?:password|passwd|pwd|pass)\s*[:=]\s*"
                    r"(?![\[<*x]|redacted|none|null|n/a|\"\"|'')\S{4,}"),
         "a password seems to be written out"),
    Rule("windows-user-path", "WARN",
         re.compile(r"(?i)(?:\b[A-Z]:\\Users\\(?!Public\\)[^\\\s]+|/mnt/[a-z]/Users/[^/\s]+)"),
         "path reveals the Windows username of the host machine"),
]


@dataclass
class Finding:
    path: str
    line: int
    rule: str
    level: str
    why: str
    sample: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.level} [{self.rule}] {self.why}: {self.sample}"


def mask(value: str) -> str:
    """Show only the first 4 characters of a match."""
    return (value[:4] + "...[masked]") if len(value) > 4 else "[masked]"


def scan_text(path: str, text: str) -> list[Finding]:
    findings: list[Finding] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        if ALLOW_MARKER in line:
            continue
        for rule in RULES:
            match = rule.pattern.search(line)
            if match:
                findings.append(Finding(path, lineno, rule.name, rule.level, rule.why, mask(match.group(0))))
    return findings


def scan_image(path: str, data: bytes) -> list[Finding]:
    """Flag EXIF/XMP metadata blocks, which can carry GPS position, device and user names."""
    markers = [(b"Exif\x00\x00", "EXIF"), (b"eXIf", "EXIF"), (b"http://ns.adobe.com/xap/1.0/", "XMP")]
    for marker, label in markers:
        if marker in data:
            return [Finding(path, 0, "image-metadata", "ERROR",
                            f"image contains {label} metadata; strip it before publishing",
                            "(re-save the screenshot, or run exiftool -all= FILE)")]
    return []


def scan_file(path: Path, display: str) -> list[Finding]:
    suffix = path.suffix.lower()
    try:
        if suffix in IMAGE_EXTENSIONS:
            return scan_image(display, path.read_bytes())
        if suffix in TEXT_EXTENSIONS:
            data = path.read_bytes()
            if b"\x00" in data[:4096]:
                return []  # binary file without a telling extension
            return scan_text(display, data.decode("utf-8", errors="replace"))
    except OSError as exc:
        print(f"{display}: could not read ({exc})", file=sys.stderr)
    return []


def repo_files(root: Path) -> list[Path]:
    """Tracked and untracked-but-not-ignored files, or a plain walk outside git."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "-co", "--exclude-standard", "-z"],
            cwd=root, check=True, capture_output=True,
        ).stdout
        return [root / p for p in out.decode("utf-8").split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        files = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            files.extend(Path(dirpath) / f for f in filenames)
        return files


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parent.parent
    targets = [Path(a) for a in argv] if argv else repo_files(root)
    findings: list[Finding] = []
    for target in targets:
        if not target.is_file():
            continue
        try:
            display = target.resolve().relative_to(root).as_posix()
        except ValueError:
            display = target.as_posix()
        findings.extend(scan_file(target, display))

    for finding in findings:
        print(finding)
    errors = sum(1 for f in findings if f.level == "ERROR")
    warns = len(findings) - errors
    if errors:
        print(f"\n{errors} error(s), {warns} warning(s). Redact the values, or add "
              f"'{ALLOW_MARKER}' to a line you have reviewed and decided is safe.", file=sys.stderr)
        return 1
    print(f"secret scan passed ({len(targets)} file(s) checked, {warns} warning(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
