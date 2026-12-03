# Publishing checklist

This repository was assembled in a **new directory** so no existing project history
could carry private material into the first commit.

## Before the first push

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e .[test]
.\.venv\Scripts\python -m pytest
$env:DOCREVIEW_FORBIDDEN_TERMS='your,private,project,terms'
python -I tools\check_public_repo.py
git status --short
```

Then read every file you intend to commit. Automated scanning is a net, not proof.

## What must never be added

- Real DOCX/DOC/PDF files, screenshots, media or review outputs.
- Client, supplier, product or project names from private work.
- Transcripts, session exports, caches or generated review results.
- Local absolute paths, usernames, internal addresses or credentials.
- Copied third-party files without license and attribution.

## Vendor snapshot

`vendor/anthropic-docx/` is preserved deliberately. Do not edit it to make tests pass.
If upstream is updated, replace the whole directory, keep its license, regenerate
`vendor/anthropic-docx.sha256.json`, and update `references/provenance.md` with the
new source identity. Record an upstream commit only if it was actually retrieved.

## Versioning

- `0.1.x`: fixes to extraction, conservative text editing, validation and docs.
- `0.2.x`: new verified capability (for example OCR candidates) plus regression tests.
- Never mark OCR, cropping, pagination, template formatting or Excel as supported until
  a corresponding tested CLI command exists.

## Creating the repository

Repository owner, name, visibility and credentials are yours to choose. This kit does
not read or store upload credentials, and it makes no network calls during normal use.
After pushing, verify that ignored files were not committed:

```powershell
git ls-files
```
