"""Structural and text-projection checks; rendering remains a separate requirement."""
from __future__ import annotations

import json
from pathlib import Path

from .package import read_package, sha256, snapshot, view_text, xml


def validate_documents(source, output, workdir=None) -> dict:
    src, out = snapshot(source), snapshot(output)
    checks = {
        "zip_and_xml_readable": True,
        "tables_unchanged": src["tables"] == out["tables"],
        "drawings_unchanged": src["drawings"] == out["drawings"],
        "vml_objects_unchanged": src["vml_objects"] == out["vml_objects"],
        "sections_unchanged": src["sections"] == out["sections"],
        "media_unchanged": src["media_sha256"] == out["media_sha256"],
        "all_referenced_styles_exist": not out["missing_styles"],
        "all_document_relationship_ids_exist": not out["missing_relationship_ids"],
        "no_unexpected_tracked_changes": out["revisions"]["ins"] >= src["revisions"]["ins"]
            and out["revisions"]["del"] >= src["revisions"]["del"],
    }
    checks["paragraph_count_unchanged"] = src["paragraphs"] == out["paragraphs"]
    result = {"source": src, "output": out, "checks": checks, "ok": all(checks.values())}
    if workdir:
        workdir = Path(workdir)
        manifest = json.loads((workdir / "manifest.json").read_text(encoding="utf-8"))
        result["source_hash_matches_manifest"] = src["sha256"] == manifest["source_sha256"]
        result["ok"] = result["ok"] and result["source_hash_matches_manifest"]
    return result


def verify_source(source, workdir) -> dict:
    actual = sha256(source)
    expected = json.loads((Path(workdir) / "manifest.json").read_text(encoding="utf-8"))["source_sha256"]
    return {"ok": actual == expected, "expected": expected, "actual": actual}


def text_projection(path, mode: str) -> str:
    if mode not in ("accepted", "rejected"):
        raise ValueError("mode must be accepted or rejected")
    return view_text(xml(read_package(path)["word/document.xml"]), "current" if mode == "accepted" else "original")
