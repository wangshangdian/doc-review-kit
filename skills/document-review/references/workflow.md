# Review workflow

1. **Scope and policy.** Identify inputs, exclusions, objective checks, delivery mode and date policy.
   Do not carry project-specific values between batches.
2. **Persistent state.** Keep a task table, decision log, manifest and per-stage outputs. Workers write
   separate result files; one coordinator merges state. Temp directories are disposable.
3. **Pilot.** Exercise extraction, location, a sample judgment, output writing and validation on one
   representative document before a batch. Never batch an unverified output method.
4. **Extract.** Use `docreview extract`. It reads DOCX/DOTX and emits paragraph/image IDs, fields,
   table membership, context, source hash and text packs. It intentionally does not guess pages.
5. **Review.** Use complete, bounded packs. Candidates conform to the JSON schema. Run image and text
   tracks independently when both are requested. Use a separate cross-chapter pass, not overlapping
   global scans in every worker.
6. **Independent verification.** Re-read evidence rather than merely assessing a candidate's wording.
   Deduplicate by document + locator + normalized evidence + category. Confirm, defer or reject.
7. **Deliver.** One reviewed issue collection is the source of truth. Comments explain; direct/tracked
   edits change only precise confirmed text. Other issues stay comments or human tasks.
8. **Validate.** Compare structure/media, issue and edit counts, comment anchors and source hash. For
   tracked text, accepted projection must show the new text and rejected projection the old text.
   Open/render outputs and inspect key pages. Report what could not be verified.
9. **Learn.** Record elapsed time, failures, retries, cache use and feedback. Add minimal synthetic
   regressions for failures; keep real customer material in a separate private store.

Large batches: group identical documents and images by content hash, keep per-unit state, and do not
regenerate successful work when a later file fails. If an output-side defect is found, stop that output
class and rerun only after the corrected method passes a new pilot.
