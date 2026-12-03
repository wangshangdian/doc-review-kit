# Observed troubleshooting and prevention

These entries are generalized from actual work. Counts, names and project evidence are deliberately
omitted. Each item distinguishes the observed symptom from the durable prevention.

## Temporary scripts disappeared between sessions
**Symptom:** code lived in a disposable environment and had to be reconstructed from transcripts.
**Prevention:** persistent source tree, versioned manifests and tests; treat temporary output as lossy.
A transcript is a recovery source of last resort, not the canonical tool repository.

## Same script filename hid different behavior
**Symptom:** one revision prototype emitted bare `delText`; another added actual `w:del/w:ins`.
**Prevention:** content hash/version, inspect XML wrappers, and test both accepted and rejected text.
Never choose a script by filename or claim it is final solely because a previous batch produced files.

## Word save introduced unrelated tracked changes
**Symptom:** opening/saving via Word automation generated revision wrappers unrelated to review edits.
**Prevention:** compare revisions before/after a no-op save, disable recording where appropriate, and
pilot the full output path before a batch. A successful earlier verification does not validate later
rewritten files; final outputs need their own checks.

## Cross-run replacement left old text behind
**Symptom:** synthetic regression initially produced new text while retaining affected original runs.
**Prevention:** map every matched text node, remove each affected direct run once, and assert accepted
text exactly. The current regression suite caught and fixed this before release.

## A simple whole-paragraph rewrite damaged local formatting
**Symptom:** placing all paragraph text into its first text node loses unrelated run-level formatting.
**Prevention:** edit only the matched span and retain formatting for unaffected text. Refuse complex runs.
Do not promote a one-batch direct-fix helper to a general-purpose editor without these tests.

## Same visible text was changed in a TOC instead of the body
**Symptom:** paragraph enumeration/field representation differed from assumptions.
**Prevention:** stable extraction IDs, exact evidence and XML field/hyperlink inspection. The simple editor
refuses field paragraphs; `occurrence_policy` must state whether same-source occurrences are in scope.

## PDF text extraction was garbled
**Symptom:** visible PDF text was readable but extracted Chinese text could not support page mapping.
**Prevention:** separate review from exact pagination, retain stable paragraph anchors, and label mapping
unresolved. Do not replace failed mapping with an unverified TOC offset. Render only when it adds value.

## OCR confused a date or classified a legitimate year as an error
**Symptom:** OCR output differed from the original image; version/copyright/certificate dates were flagged.
**Prevention:** OCR candidates only; inspect original pixels and field semantics. Cache by content hash
and engine/config version, not media filename. OCR is not yet part of this release's CLI.

## Large worker packs caused long waits and duplicated global findings
**Symptom:** too few broad workers took much longer and overlapped on cross-chapter issues.
**Prevention:** complete bounded chapter packs, one global pass, structured candidates, independent review.
There is no universal ideal worker count; measure confirmation rate and elapsed time on your own eval set.

## Dependency installation or model rate limiting blocked the main line
**Symptom:** repeated install timeouts and long rate-limit waits delayed local work.
**Prevention:** preflight dependencies, persist environments, run local extraction/validation while waiting,
and resume from task state. Do not repeatedly restart long jobs against an opaque timeout.

## Batch output defects forced broad rework
**Symptom:** a writing-side defect was discovered only after many documents had been generated.
**Prevention:** output-class pilot gate, automatic invariant checks and quarantine of the affected batch.
Review quality and output validity are separate gates; both must pass.
