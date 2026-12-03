"""Minimal, safe DOCX package primitives; no document-format guessing."""
from __future__ import annotations

import hashlib
import os
import stat
import tempfile
import zipfile
from pathlib import Path, PurePosixPath, PureWindowsPath

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
V = "urn:schemas-microsoft-com:vml"
PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = {"w": W, "r": R, "a": A, "v": V}
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
PARSER = etree.XMLParser(resolve_entities=False, no_network=True, remove_blank_text=False)


def qn(local: str) -> str:
    return f"{{{W}}}{local}"


def sha256(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _check_member(name: str, attributes: int) -> None:
    if stat.S_ISLNK(attributes >> 16) or PureWindowsPath(name).anchor:
        raise ValueError(f"Unsafe DOCX entry: {name!r}")
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts:
        raise ValueError(f"Unsafe DOCX entry: {name!r}")


def read_package(path: str | Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as z:
        bad = z.testzip()
        if bad:
            raise ValueError(f"DOCX ZIP CRC failure: {bad}")
        return {i.filename: z.read(i) for i in z.infolist()
                if not i.is_dir() and not _check_member(i.filename, i.external_attr)}


def xml(data: bytes):
    return etree.fromstring(data, PARSER)


def write_package(files: dict[str, bytes], output: str | Path) -> None:
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=output.name + ".", suffix=".tmp", dir=output.parent)
    try:
        with os.fdopen(fd, "wb") as stream, zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as z:
            for name in sorted(files):
                _check_member(name, 0)
                z.writestr(name, files[name], compress_type=(
                    zipfile.ZIP_STORED if name == "[Content_Types].xml" else zipfile.ZIP_DEFLATED
                ))
        os.replace(tmp, output)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def paragraph_nodes(root):
    body = root.find("w:body", NS)
    if body is None:
        raise ValueError("DOCX has no w:body")
    # Keep nested table/textbox paragraphs: they need their own stable IDs.
    return list(body.iter(qn("p")))


def paragraph_text(p, mode: str = "current") -> str:
    """current = inserted + ordinary text; original = deleted + ordinary text."""
    out = []
    for node in p.iter():
        if node.tag not in (qn("t"), qn("delText"), qn("tab"), qn("br"), qn("cr")):
            continue
        ancestors = list(node.iterancestors())
        in_ins = any(a.tag == qn("ins") for a in ancestors)
        in_del = any(a.tag == qn("del") for a in ancestors) or node.tag == qn("delText")
        if mode == "current" and in_del:
            continue
        if mode == "original" and in_ins:
            continue
        out.append("\t" if node.tag == qn("tab") else "\n" if node.tag in (qn("br"), qn("cr")) else node.text or "")
    return "".join(out)


def view_text(root, mode: str) -> str:
    return "\n".join(paragraph_text(p, mode) for p in paragraph_nodes(root))


def is_field_paragraph(p) -> bool:
    return bool(p.xpath(".//w:instrText|.//w:fldChar|.//w:fldSimple|.//w:hyperlink", namespaces=NS))


def snapshot(path: str | Path) -> dict:
    files = read_package(path)
    root = xml(files["word/document.xml"])
    style_ids = set()
    if "word/styles.xml" in files:
        styles = xml(files["word/styles.xml"])
        style_ids = {s.get(qn("styleId")) for s in styles.findall("w:style", NS)}
    referenced_styles = {x.get(qn("val")) for x in root.xpath("//w:pStyle|//w:rStyle", namespaces=NS)}
    rel_ids = set()
    if "word/_rels/document.xml.rels" in files:
        rels = xml(files["word/_rels/document.xml.rels"])
        rel_ids = {r.get("Id") for r in rels}
    used_rel_ids = set(root.xpath("//@r:embed|//@r:id|//@r:link", namespaces=NS))
    return {
        "sha256": sha256(path),
        "xml_parts": sum(n.endswith(".xml") for n in files),
        "paragraphs": len(root.xpath("//w:p", namespaces=NS)),
        "tables": len(root.xpath("//w:tbl", namespaces=NS)),
        "drawings": len(root.xpath("//w:drawing", namespaces=NS)),
        "vml_objects": len(root.xpath("//w:pict", namespaces=NS)),
        "sections": len(root.xpath("//w:sectPr", namespaces=NS)),
        "visible_characters": len("".join(root.xpath("//w:t/text()", namespaces=NS))),
        "revisions": {t: len(root.xpath(f"//w:{t}", namespaces=NS)) for t in ("ins", "del")},
        "comments": len(root.xpath("//w:commentReference", namespaces=NS)),
        "missing_styles": sorted(x for x in referenced_styles - style_ids if x),
        "missing_relationship_ids": sorted(x for x in used_rel_ids - rel_ids if x),
        "toc_fields": sum("TOC" in x for x in root.xpath("//w:instrText/text()", namespaces=NS)),
        "media_sha256": {n: hashlib.sha256(d).hexdigest() for n, d in files.items() if n.startswith("word/media/")},
    }
