---
name: document-review
description: Evidence-based review of Word/DOCX documents, including text and image consistency, structured issue review, comments, tracked changes, and delivery validation. Use for document auditing, proofreading, logical consistency checks, or safe Word revision workflows.
---

# Document review

Use deterministic tools for file operations and independent judgment for findings. The original
files are read-only. Work in a task directory outside the public toolkit repository.

## Preserve the source knowledge

For DOCX structure, comments, tracked changes, run fragmentation, acceptance/rejection semantics
and rendering requirements, read the complete preserved upstream skill before editing:

`vendor/anthropic-docx/SKILL.md` (path relative to the repository root).

That snapshot is the exact local source loaded during the original work; its license and file
hashes are preserved. It is not a memory-based substitute. If the host already exposes an
equivalent `docx` skill, it may be used too; do not modify its scripts. This toolkit's CLI
calls the preserved comment helper directly, without requiring a particular host plugin.

## Decide the task before processing

Confirm scope, objective-error criteria, image scope, date policy, cross-document comparison,
delivery mode and whether image cropping is allowed. Use project-specific values, never a
historical project's dates or product names. Read these only as needed:

- `references/workflow.md`: end-to-end review and delivery.
- `references/review-rules.md`: evidence, false positives and severity.
- `references/docx-internals.md`: verified DOCX invariants and safe modification boundaries.
- `references/troubleshooting.md`: observed failures and prevention.
- `references/optimization.md`: caching, task sizing and feedback-driven improvement.
- `references/provenance.md`: what is upstream, independently implemented, observed or inferred.

## Minimal loop

1. Inventory reusable tools; do not rewrite extraction or revision code ad hoc.
2. Create a persistent task table, decision log and file manifest. Use a small end-to-end sample.
3. Run `docreview extract INPUT.docx --workdir WORKDIR`. Legacy DOC must first be converted to
   a separate DOCX and checked; this release does not perform conversion.
4. Review the generated packs by complete chapter where possible. Do not ask multiple reviewers
   to repeat the same global scan. Run one separate cross-chapter check only when requested.
5. Output candidate JSONL conforming to `schemas/issue.schema.json`. OCR, if separately used,
   creates candidates only; inspect original images before confirming an image issue.
6. Independently review original evidence, merge duplicates, and set `confirmed`, `pending` or
   `rejected`. Retain rejection reasons. Evidence that needs real-world testing is not fixed by
   polishing the prose.
7. Use `docreview apply INPUT.docx --issues REVIEWED.jsonl --output OUTPUT.docx` on a new copy.
   Only confirmed `direct_fix` and `tracked_fix` items alter text. Field/hyperlink edits are
   refused. Structural edits, automatic numbering and paragraph splitting need a separate tool.
8. Run `docreview validate`, `docreview verify-source`, and the appropriate XML text projections.
   Then open/render the final document and inspect key pages. Static validation alone is not proof.
9. Record stage timings, cache hits, candidate outcomes, human accept/reject and missed issues.
   Promote a new rule or prompt only after regression checks show no quality loss.

Do not invent page numbers. The CLI deliberately emits `page_mapping: not_attempted`; stable
paragraph IDs plus source anchors are always available. Add page numbers only from verified
rendering/mapping, otherwise mark them unresolved.
