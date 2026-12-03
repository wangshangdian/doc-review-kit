"""Heuristic pre-publication check. Not a substitute for reading every staged file.

Usage: python -I tools/check_public_repo.py [--root .] [--include-vendor]
Exit code 1 when any flag is found.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", ".venv", ".pytest_cache", ".smoke", "__pycache__"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".docx", ".doc", ".dotx", ".pdf", ".png", ".jpg",
                 ".jpeg", ".tif", ".tiff", ".zip", ".7z", ".rar", ".xlsx", ".xls"}

PATTERNS = {
    "absolute_user_path": re.compile(r"[A-Za-z]:\\Users\\|/sessions/|AppData\\Local|/home/[^/\s]+/"),
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "private_key": re.compile(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY"),
    "token_like": re.compile(r"sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}"),
}
# Project-specific terms are configurable so this tool stays generic.
EXTRA_TERMS_ENV = "DOCREVIEW_FORBIDDEN_TERMS"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--include-vendor", action="store_true",
                    help="Also scan the preserved upstream snapshot")
    args = ap.parse_args()
    root = args.root.resolve()
    import os
    extra = [t for t in os.environ.get(EXTRA_TERMS_ENV, "").split(",") if t.strip()]
    patterns = dict(PATTERNS)
    if extra:
        patterns["configured_term"] = re.compile("|".join(map(re.escape, extra)))

    files, flags = [], []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if rel.startswith("vendor/") and not args.include_vendor:
            continue
        if rel == "tools/check_public_repo.py":
            continue  # its own regex literals are not repository content
        if path.suffix.lower() in SKIP_SUFFIXES:
            flags.append((rel, "binary file (verify it is synthetic and intended)"))
            continue
        files.append(rel)
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError) as exc:
            flags.append((rel, f"unreadable as UTF-8: {exc}"))
            continue
        for name, pattern in patterns.items():
            for match in pattern.finditer(text):
                line = text[:match.start()].count("\n") + 1
                flags.append((f"{rel}:{line}", f"{name}: {match.group(0)[:60]}"))

    print(f"Scanned {len(files)} text files under {root}")
    if not flags:
        print("No heuristic flags. Manual review of staged text is still required.")
        return 0
    print(f"{len(flags)} flag(s):")
    for location, reason in flags:
        print(f"  {location}: {reason}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
