# Provenance and fidelity

## Preserved upstream source

`vendor/anthropic-docx/` is copied without source edits from the Anthropic-managed docx skill that
was actually loaded in the original local sessions. The local plugin identified itself as
`anthropic-skills` version `1.0.0`. Its license is Apache-2.0 and is retained in that directory.

`vendor/anthropic-docx.sha256.json` records SHA-256 for all 61 preserved files. It records
`upstream_commit: null` because the upstream repository could not be reached during packaging.
The snapshot is not represented as the latest upstream version. Upstream project:
https://github.com/anthropics/skills

## What comes from where

| Category | Treatment |
|---|---|
| DOCX package/run/comment/tracked-change semantics | Read the full preserved upstream skill; our internals note is only a working summary |
| Comment satellite parts and relationships | Invoke the preserved upstream `comment.py` helper at runtime |
| Review workflow, evidence boundaries, batching and feedback | Generalized from observed document-review work, not claimed as upstream instructions |
| Extraction, issue application, projections and safety checks | Independent implementation in `src/docreview/`, covered by synthetic tests |
| OCR/cropping/page mapping/template formatting | Historical lessons only unless explicitly listed as implemented in README |

## Avoiding distortion

- Preserve original source and license instead of reconstructing it from memory.
- Distinguish observed failures from generalized recommendations and from tested code.
- Keep known limitations next to the feature description.
- Record tool/source versions and hash preserved files.
- A successful test demonstrates only its fixture; it is not proof of all Word documents.
- Human-reviewed findings, not model self-assessment, form trusted quality labels.
- Update upstream as a deliberate, reviewed change; never silently overwrite the baseline.

This is an independent project and is not endorsed by Anthropic.
