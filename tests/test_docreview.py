from pathlib import Path
import zipfile

import pytest

from docreview.apply import apply_issues
from docreview.extract import extract_document
from docreview.package import read_package, xml, NS, qn, paragraph_text, paragraph_nodes
from docreview.validate import text_projection, validate_documents, verify_source
from fixtures import issue, make_docx


def test_extract_split_runs_and_source_hash(tmp_path):
    src = tmp_path / "synthetic.docx"
    make_docx(src, split=True)
    result = extract_document(src, tmp_path / "work", max_chars=100)
    paragraphs = __import__("json").loads((tmp_path / "work/paragraphs.json").read_text())
    assert paragraphs[0]["text"] == "Alpha brave world"
    assert paragraphs[0]["style"] == "Heading1"
    assert verify_source(src, tmp_path / "work")["ok"]
    assert result["review_packs"] >= 1


@pytest.mark.parametrize("tracked", [False, True])
def test_replace_across_runs_and_comment(tmp_path, tracked):
    src, out = tmp_path / "synthetic.docx", tmp_path / "out.docx"
    make_docx(src, split=True)
    issues = tmp_path / "issues.jsonl"
    issues.write_text(issue("tracked_fix" if tracked else "direct_fix") + "\n")
    result = apply_issues(src, issues, out)
    assert result["applied"] == ["SYN-001"]
    expected = "Alpha careful world"
    assert text_projection(out, "accepted").splitlines()[0] == expected
    if tracked:
        assert text_projection(out, "rejected").splitlines()[0] == "Alpha brave world"
    files = read_package(out)
    root = xml(files["word/document.xml"])
    assert len(root.xpath("//w:commentReference", namespaces=NS)) == 1
    assert "word/comments.xml" in files
    if tracked:
        assert len(root.xpath("//w:del/w:r/w:delText[text()='brave']", namespaces=NS)) == 1
        assert len(root.xpath("//w:ins/w:r/w:t[text()='careful']", namespaces=NS)) == 1
    check = validate_documents(src, out)
    assert check["ok"], check


def test_table_paragraph_has_stable_id_and_can_change(tmp_path):
    src, out = tmp_path / "table.docx", tmp_path / "table-out.docx"
    make_docx(src, split=True, table=True)
    (tmp_path / "issues.jsonl").write_text(issue("direct_fix", "") + "\n")
    apply_issues(src, tmp_path / "issues.jsonl", out)
    assert text_projection(out, "accepted").startswith("Alpha careful world")
    assert validate_documents(src, out)["checks"]["tables_unchanged"]


def test_field_edit_is_refused_without_output(tmp_path):
    src, out = tmp_path / "field.docx", tmp_path / "must-not-exist.docx"
    make_docx(src, field=True)
    (tmp_path / "issues.jsonl").write_text(issue() + "\n")
    with pytest.raises(ValueError, match="refused"):
        apply_issues(src, tmp_path / "issues.jsonl", out)
    assert not out.exists()


def test_nonconfirmed_item_is_not_changed(tmp_path):
    src, out = tmp_path / "plain.docx", tmp_path / "plain-out.docx"
    make_docx(src)
    (tmp_path / "issues.jsonl").write_text('{"issue_id":"SYN-002","paragraph_id":"P0001","review_status":"pending","action":"direct_fix","find":"brave","replace":"bad"}\n')
    result = apply_issues(src, tmp_path / "issues.jsonl", out)
    assert result["applied"] == []
    assert text_projection(out, "accepted") == text_projection(src, "accepted")
