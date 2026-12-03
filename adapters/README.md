# Adapters

The portable interface is the CLI plus `skills/document-review/SKILL.md`. Adapters
contain only host-specific wiring; they must not fork the review logic or SOP.

## Any agent with a documented skills directory

Copy or link `skills/document-review/` into the directory that host documents.
Do not invent a path: consult that host's own documentation. The skill frontmatter
uses only the common `name` and `description` fields.

## Any agent without skills

Give it these three files in this order:

1. `skills/document-review/SKILL.md`
2. `skills/document-review/references/review-rules.md`
3. `skills/document-review/references/workflow.md`

Then provide the task directory, the CLI command to run, and the issue schema.

## AGENTS.md-style hosts

Add a short project instruction that points to `SKILL.md` and the CLI. Keep it a
pointer, not a second copy of the workflow. Whether `AGENTS.md` is auto-loaded is
host-specific and is not assumed here.

## Hosts with subagents

Give each worker a disjoint set of complete review packs and require JSONL output.
Run one separate global cross-chapter check. A single-agent host runs the same packs
serially. Do not prescribe a vendor or model name.

## Hosts without Word

Core extraction, text edits and structural validation are cross-platform. Real
pagination, native field refresh and visual rendering need Word or another verified
renderer. If unavailable, deliver stable paragraph locators and state that page
numbers and rendering were not verified.
