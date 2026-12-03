"""One CLI shared by all hosts; the agent is responsible for review judgment."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from .apply import apply_issues
from .extract import extract_document
from .validate import text_projection, validate_documents, verify_source


def emit(value) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def main() -> None:
    p = argparse.ArgumentParser(prog="docreview", description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    e = sub.add_parser("extract", help="Extract text, media and review packs")
    e.add_argument("input", type=Path)
    e.add_argument("--workdir", type=Path, required=True)
    e.add_argument("--max-chars", type=int, default=6500)
    a = sub.add_parser("apply", help="Apply reviewed JSONL to a DOCX copy")
    a.add_argument("input", type=Path)
    a.add_argument("--issues", type=Path, required=True)
    a.add_argument("--output", type=Path, required=True)
    a.add_argument("--author", default="Document Review")
    v = sub.add_parser("validate", help="Compare source/output structure and media")
    v.add_argument("--source", type=Path, required=True)
    v.add_argument("--output", type=Path, required=True)
    v.add_argument("--workdir", type=Path)
    s = sub.add_parser("verify-source", help="Verify source hash against extraction manifest")
    s.add_argument("input", type=Path)
    s.add_argument("--workdir", type=Path, required=True)
    t = sub.add_parser("project-text", help="Print accepted or rejected XML text projection")
    t.add_argument("input", type=Path)
    t.add_argument("--mode", choices=["accepted", "rejected"], required=True)
    args = p.parse_args()
    if args.command == "extract":
        if args.max_chars < 100:
            p.error("--max-chars must be at least 100")
        result = extract_document(args.input, args.workdir, args.max_chars)
    elif args.command == "apply":
        if args.input.resolve() == args.output.resolve():
            p.error("Input and output must differ; the source is read-only")
        if args.output.exists():
            p.error("Output already exists; refusing to overwrite it")
        result = apply_issues(args.input, args.issues, args.output, args.author)
    elif args.command == "validate":
        result = validate_documents(args.source, args.output, args.workdir)
    elif args.command == "verify-source":
        result = verify_source(args.input, args.workdir)
    else:
        print(text_projection(args.input, args.mode))
        return
    emit(result)
    if not result.get("ok", True):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
