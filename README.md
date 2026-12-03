# DocReview Kit

Host-neutral tools and operating knowledge for evidence-based review of Word documents.
It is not a Claude plugin and does not require a particular model vendor. Use the Python
CLI alone, or give the included `SKILL.md` and SOP to an agent.

## What is included

Release status: **v0.1.0**. Only the items below have CLI code and synthetic regression tests; other lessons are documented as workflow guidance.

- DOCX extraction with stable paragraph IDs, styles, field flags, media references and context.
- Text review packs with deterministic chunking.
- One issue JSONL format for candidate generation, independent review and delivery.
- Comment anchoring, direct text fixes and tracked changes on a **copy**, never the input.
- Structural snapshots, accepted/rejected text projections and source-hash verification.
- The exact Anthropic docx skill snapshot loaded during the original work, with its license.
- Generalized SOPs, troubleshooting notes and synthetic regression tests.

**Not yet implemented:** OCR, image cropping, automatic page-number mapping, Excel output,
template restyling and automatic model/subagent orchestration. The SOP describes those
workflows, but does not pretend this release automates them.

## Install

Python 3.11+ is required. The core tools are cross-platform; Microsoft Word is optional
and only needed for rendering, true pagination or native field refresh.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e .[test]
.\.venv\Scripts\python -m pytest
```

## Minimal review loop

Keep real inputs and outputs outside this public repository.

```powershell
docreview extract .\input.docx --workdir .\work
```

This creates `manifest.json`, `paragraphs.json`, `image_instances.json`, `review-packs/`
and extracted media. Give the text packs and `references/review-rules.md` to any agent.
Ask for JSONL conforming to `schemas/issue.schema.json`; then independently review it.

```powershell
docreview apply .\input.docx --issues .\work\reviewed.jsonl --output .\work\output.docx
```

Only `direct_fix` and `tracked_fix` actions edit text. Comments are added for every issue
with nonempty `comment` text. Each text change must match exactly once in its target paragraph;
`tracked_fix` is rejected on field/hyperlink paragraphs and structural edits are not attempted.

```powershell
docreview validate --source .\input.docx --output .\work\output.docx
docreview verify-source .\input.docx --workdir .\work
```

`validate` reports structural invariants and, when the input manifest has expected hashes,
verifies the accepted and rejected text projections for tracked changes. Static checks do
not replace opening/rendering the final document and reviewing key pages.

## Agent use

The portable entry point is `skills/document-review/SKILL.md`. It contains only common
frontmatter (`name`, `description`); host-specific permission and model fields are omitted.
Copy the directory into an agent's documented skills location, or paste it into any agent
with the CLI instructions. `adapters/` contains thin integration notes, not duplicated SOPs.

An agent with subagents can run independent chunk reviews in parallel. A single-agent host
runs the same packs serially. Model names are deliberately not prescribed.

## Provenance and fidelity

`vendor/anthropic-docx/` is an unmodified copy of the docx skill actually loaded in the
original local work, including its Apache-2.0 license. `vendor/anthropic-docx.sha256.json`
records its file hashes and local plugin version. It is a preserved source, not a claim
to be the latest upstream commit or an Anthropic-endorsed distribution.

Our main skill first points agents to that full source, then adds review-specific workflow,
observed failure modes and independently implemented helpers. Where a lesson was corrected
(for example, unreliable page-number inference), the current limitation is stated explicitly.
See `skills/document-review/references/provenance.md`.

## Privacy and licensing

No real reports, screenshots, review results, transcripts, client names or local project
paths are included. Test DOCX files are generated from synthetic XML by the test suite;
binary Office files are ignored by default. Run `python tools/check_public_repo.py` before
publishing, then manually inspect every staged text file. Automated checks are not a privacy
guarantee.

This project is licensed under Apache-2.0. The vendored Anthropic material retains its own
license and attribution; see `NOTICE` and `THIRD_PARTY_NOTICES.md`.
