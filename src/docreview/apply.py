"""Apply reviewed issues to a DOCX copy using conservative text surgery."""
from __future__ import annotations

import copy
import json
from pathlib import Path

from lxml import etree

from .package import NS, W, XML_SPACE, is_field_paragraph, paragraph_nodes, paragraph_text, qn, read_package, write_package, xml
from .vendor import add_official_comment


def _runs(p):
    return [r for r in p if r.tag == qn("r")]


def _new_run(source_run, text: str, deleted: bool = False):
    r = etree.Element(qn("r"))
    rpr = source_run.find("w:rPr", NS) if source_run is not None else None
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    t = etree.SubElement(r, qn("delText") if deleted else qn("t"))
    t.set(XML_SPACE, "preserve")
    t.text = text
    return r


def _wrapper(kind: str, run, wid: int, author: str, date: str):
    el = etree.Element(qn(kind))
    el.set(qn("id"), str(wid))
    el.set(qn("author"), author)
    el.set(qn("date"), date)
    el.append(run)
    return el


def _spans(p, find: str):
    runs, text_nodes = _runs(p), []
    for r in runs:
        # Existing revisions and hyperlinks are outside the simple direct-run contract.
        if r.xpath(".//w:delText|.//w:drawing|.//w:object|.//w:fldChar|.//w:instrText", namespaces=NS):
            raise ValueError("Paragraph contains revisions, fields or objects; automatic text edit refused")
        for t in r.findall("w:t", NS):
            text_nodes.append((r, t))
    full = "".join(t.text or "" for _, t in text_nodes)
    if full.count(find) != 1:
        raise ValueError(f"Expected one exact paragraph match, found {full.count(find)}")
    start = full.index(find)
    end = start + len(find)
    spans, cursor = [], 0
    for r, t in text_nodes:
        n = len(t.text or "")
        spans.append((cursor, cursor + n, r, t))
        cursor += n
    return full, start, end, [x for x in spans if x[0] < end and x[1] > start]


def replace_in_paragraph(p, find: str, replacement: str, tracked: bool, wid: int, author: str, date: str) -> None:
    full, start, end, affected = _spans(p, find)
    if not affected:
        raise ValueError("Empty find string or no text nodes")
    first, last = affected[0], affected[-1]
    prefix = full[first[0]:start]
    suffix = full[end:last[1]]
    source_run = first[2]
    insert_at = list(p).index(source_run)
    replacement_nodes = []
    if prefix:
        replacement_nodes.append(_new_run(source_run, prefix))
    if tracked:
        replacement_nodes.append(_wrapper("del", _new_run(source_run, find, True), wid, author, date))
        if replacement:
            replacement_nodes.append(_wrapper("ins", _new_run(source_run, replacement), wid + 1, author, date))
    elif replacement:
        replacement_nodes.append(_new_run(source_run, replacement))
    if suffix:
        replacement_nodes.append(_new_run(source_run, suffix))
    affected_runs = []
    for _, _, r, _ in affected:
        if r not in affected_runs:
            affected_runs.append(r)
    for r in affected_runs:
        if r in list(p):
            p.remove(r)
    for node in replacement_nodes:
        p.insert(insert_at, node)
        insert_at += 1


def _marker(p, cid: int):
    start = etree.Element(qn("commentRangeStart"))
    start.set(qn("id"), str(cid))
    ppr = p.find("w:pPr", NS)
    p.insert(1 if ppr is not None else 0, start)
    end = etree.SubElement(p, qn("commentRangeEnd"))
    end.set(qn("id"), str(cid))
    r = etree.SubElement(p, qn("r"))
    rpr = etree.SubElement(r, qn("rPr"))
    style = etree.SubElement(rpr, qn("rStyle"))
    style.set(qn("val"), "CommentReference")
    ref = etree.SubElement(r, qn("commentReference"))
    ref.set(qn("id"), str(cid))


def apply_issues(source, issues_path, output, author="Document Review", date="2026-01-01T00:00:00Z") -> dict:
    issues = [json.loads(line) for line in Path(issues_path).read_text(encoding="utf-8").splitlines() if line.strip()]
    files = read_package(source)
    root = xml(files["word/document.xml"])
    paragraphs = {f"P{i:04d}": p for i, p in enumerate(paragraph_nodes(root), 1)}
    comments_by_pid = {}
    next_revision = max([0] + [int(x) for x in root.xpath("//w:ins/@w:id|//w:del/@w:id", namespaces=NS) if str(x).isdigit()]) + 1
    applied, skipped = [], []
    for issue in issues:
        if issue.get("review_status") != "confirmed":
            skipped.append(issue.get("issue_id"))
            continue
        action = issue.get("action", "comment")
        pid = issue["paragraph_id"]
        p = paragraphs[pid]
        if issue.get("original_text") and issue["original_text"] not in paragraph_text(p):
            raise ValueError(f'{issue["issue_id"]}: original_text not found in {pid}')
        if action in ("direct_fix", "tracked_fix"):
            if not issue.get("find"):
                raise ValueError(f'{issue["issue_id"]}: find is required')
            if is_field_paragraph(p):
                raise ValueError(f'{issue["issue_id"]}: field/hyperlink/TOC edits refused')
            replace_in_paragraph(p, issue["find"], issue.get("replace", ""),
                                 action == "tracked_fix", next_revision, author, date)
            if action == "tracked_fix":
                next_revision += 2
            applied.append(issue["issue_id"])
        elif action != "comment":
            raise ValueError(f'{issue["issue_id"]}: unsupported action {action!r}')
        elif not issue.get("comment"):
            raise ValueError(f'{issue["issue_id"]}: comment action requires comment text')
        if issue.get("comment"):
            comments_by_pid.setdefault(pid, []).append(issue["comment"])

    if comments_by_pid:
        temp = Path(output).parent / (Path(output).name + ".unpacked")
        if temp.exists():
            raise FileExistsError(f"Refusing to overwrite temporary path {temp}")
        # Official helper expects an unpacked package and supplies all comment relationships.
        import shutil, zipfile
        from .package import _check_member
        temp.mkdir(parents=True)
        with zipfile.ZipFile(source) as z:
            for info in z.infolist():
                _check_member(info.filename, info.external_attr)
                if not info.is_dir():
                    target = temp / info.filename
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(z.read(info))
        for pid, texts in comments_by_pid.items():
            for text in texts:
                cid = add_official_comment(temp, text, author=author)
                _marker(paragraphs[pid], cid)
        (temp / "word/document.xml").write_bytes(etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True))
        files = {p.relative_to(temp).as_posix(): p.read_bytes() for p in temp.rglob("*") if p.is_file()}
        shutil.rmtree(temp)
    files["word/document.xml"] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    write_package(files, output)
    return {"applied": applied, "skipped": skipped, "comments": sum(map(len, comments_by_pid.values()))}
