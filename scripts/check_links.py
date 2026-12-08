#!/usr/bin/env python3
"""Check that relative links and images in Markdown files point at files that exist.

Usage:
    python scripts/check_links.py

External links (http, https, mailto) and in-page anchors are not fetched; only
links to files inside the repo are checked, so the README index never points at
a write-up that was renamed or not committed.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "#", "tel:")
SKIP_DIRS = {".git", "node_modules", "__pycache__", "templates"}  # templates hold placeholder links on purpose
FENCE = re.compile(r"^\s*(```|~~~)")


def markdown_files(root: Path) -> list[Path]:
    return [p for p in root.rglob("*.md") if not SKIP_DIRS.intersection(p.relative_to(root).parts)]


def check(root: Path) -> list[str]:
    problems = []
    for md in markdown_files(root):
        in_fence = False
        for lineno, line in enumerate(md.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if FENCE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for target in LINK.findall(line):
                if target.startswith(SKIP_PREFIXES) or target.startswith("<"):
                    continue
                path_part = unquote(target.split("#", 1)[0].split("?", 1)[0])
                if not path_part:
                    continue
                resolved = (root / path_part.lstrip("/")) if path_part.startswith("/") else (md.parent / path_part)
                if not resolved.exists():
                    problems.append(f"{md.relative_to(root).as_posix()}:{lineno}: broken link -> {target}")
    return problems


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    problems = check(root)
    for p in problems:
        print(p)
    if problems:
        print(f"\n{len(problems)} broken relative link(s).", file=sys.stderr)
        return 1
    print("link check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
