"""Generate tiny DOCX packages entirely from synthetic XML."""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

CONTENT_TYPES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''
ROOT_RELS = '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''
DOC_RELS = '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>'''
STYLES = '''<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:style w:type="paragraph" w:styleId="Normal"/><w:style w:type="paragraph" w:styleId="Heading1"/>
<w:style w:type="character" w:styleId="CommentReference"/>
</w:styles>'''


def make_docx(path: Path, split=False, table=False, field=False) -> None:
    runs = '<w:r><w:t xml:space="preserve">Alpha </w:t></w:r><w:r><w:rPr><w:b/></w:rPr><w:t>brave</w:t></w:r><w:r><w:t xml:space="preserve"> world</w:t></w:r>' if split else '<w:r><w:t>Alpha brave world</w:t></w:r>'
    first = f'<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>{runs}</w:p>'
    if field:
        first = '<w:p><w:hyperlink><w:r><w:t>Alpha brave world</w:t></w:r></w:hyperlink><w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText> TOC </w:instrText></w:r></w:p>'
    if table:
        first = f'<w:tbl><w:tr><w:tc><w:p>{runs}</w:p></w:tc></w:tr></w:tbl>'
    document = f'''<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>
{first}<w:p><w:r><w:t>Second paragraph.</w:t></w:r></w:p><w:sectPr/></w:body></w:document>'''
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", ROOT_RELS)
        z.writestr("word/document.xml", document)
        z.writestr("word/styles.xml", STYLES)
        z.writestr("word/_rels/document.xml.rels", DOC_RELS)


def issue(action="tracked_fix", comment="Synthetic evidence") -> str:
    return json.dumps({"issue_id": "SYN-001", "paragraph_id": "P0001", "review_status": "confirmed",
                       "action": action, "original_text": "brave", "find": "brave", "replace": "careful",
                       "comment": comment})
