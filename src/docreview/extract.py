"""Extract stable review units without changing the source document."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .package import NS, R, W, qn, paragraph_nodes, paragraph_text, read_package, sha256, xml


def extract_document(source: str | Path, workdir: str | Path, max_chars: int = 6500) -> dict:
    source, workdir = Path(source), Path(workdir)
    if source.suffix.lower() not in (".docx", ".dotx"):
        raise ValueError("Input must be DOCX/DOTX; convert legacy DOC in a separate, verified step")
    files = read_package(source)
    root = xml(files["word/document.xml"])
    rels = {r.get("Id"): r.get("Target") for r in xml(files["word/_rels/document.xml.rels"])}
    workdir.mkdir(parents=True, exist_ok=True)
    media_dir = workdir / "media"
    media_dir.mkdir(exist_ok=True)

    paragraphs, images = [], []
    for i, p in enumerate(paragraph_nodes(root), 1):
        pid = f"P{i:04d}"
        ppr = p.find("w:pPr", NS)
        ps = ppr.find("w:pStyle", NS) if ppr is not None else None
        targets = []
        for b in p.xpath(".//a:blip", namespaces=NS):
            ref = b.get(f"{{{R}}}embed") or b.get(f"{{{R}}}link")
            if ref in rels:
                targets.append(rels[ref])
        for im in p.xpath(".//v:imagedata", namespaces=NS):
            ref = im.get(f"{{{R}}}id")
            if ref in rels:
                targets.append(rels[ref])
        paragraphs.append({
            "paragraph_id": pid,
            "style": ps.get(qn("val"), "") if ps is not None else "",
            "text": paragraph_text(p, "original"),
            "has_field": bool(p.xpath(".//w:instrText|.//w:fldChar|.//w:fldSimple", namespaces=NS)),
            "in_table": bool(p.xpath("ancestor::w:tbl", namespaces=NS)),
            "image_targets": targets,
        })
        for target in targets:
            name = Path(target).name
            part = "word/" + target.lstrip("/") if not target.startswith("word/") else target
            if part not in files:
                raise ValueError(f"Image relationship points outside known media: {target}")
            data = files[part]
            (media_dir / name).write_bytes(data)
            images.append({
                "image_id": f"I{len(images) + 1:04d}", "paragraph_id": pid,
                "media_name": name, "file": str(media_dir / name),
                "sha256": hashlib.sha256(data).hexdigest(),
                "caption_or_paragraph": paragraphs[-1]["text"],
            })
    by_para = {p["paragraph_id"]: i for i, p in enumerate(paragraphs)}
    for im in images:
        i = by_para[im["paragraph_id"]]
        before = [p["text"] for p in paragraphs[max(0, i - 6):i] if p["text"].strip()]
        after = [p["text"] for p in paragraphs[i + 1:i + 7] if p["text"].strip()]
        im["context_before"] = "\n".join(before[-4:])
        im["context_after"] = "\n".join(after[:4])

    packs_dir = workdir / "review-packs"
    packs_dir.mkdir(exist_ok=True)
    groups, current, count = [], [], 0
    for p in paragraphs:
        if not p["text"].strip():
            continue
        boundary = p["style"].lower().startswith(("heading", "标题"))
        if current and (count + len(p["text"]) > max_chars or (boundary and count >= max_chars // 3)):
            groups.append(current)
            current, count = [], 0
        current.append(p)
        count += len(p["text"])
    if current:
        groups.append(current)
    index = []
    for i, group in enumerate(groups, 1):
        task_id = f"T{i:03d}"
        content = "\n".join(f'[{p["paragraph_id"]}][{p["style"]}] {p["text"]}' for p in group)
        path = packs_dir / f"{task_id}.txt"
        path.write_text(
            "Review only the supplied text. Report evidence-backed objective issues; "
            "do not edit files. Return JSONL using schemas/issue.schema.json. "
            "Do not duplicate findings across packs.\n\n" + content, encoding="utf-8")
        index.append({"task_id": task_id, "file": str(path),
                      "paragraphs": [group[0]["paragraph_id"], group[-1]["paragraph_id"]]})

    manifest = {
        "schema_version": "1.0", "source_name": source.name,
        "source_sha256": sha256(source), "source_bytes": source.stat().st_size,
        "paragraph_count": len(paragraphs), "image_count": len(images),
        "page_mapping": "not_attempted", "review_packs": len(groups),
    }
    outputs = {
        "manifest.json": manifest, "paragraphs.json": paragraphs,
        "image_instances.json": images, "review-packs/index.json": index,
    }
    for rel, value in outputs.items():
        (workdir / rel).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest
