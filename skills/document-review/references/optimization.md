# Optimization without losing review quality

## Reuse before inference

- Cache source extraction by file content hash + extractor version.
- Cache image OCR by image content hash + engine/language/parameters + OCR version.
- Group exact duplicate images and optionally flag perceptual duplicates for human review.
- Reuse a completed task pack only if source hash, review rules and prompt/schema versions match.
- Store cache outside a public repository; cached text can contain the same private data as inputs.

## Route by task, not by fashion

Disable image work when the user has excluded it. Do not render solely to obtain unrequested page numbers.
Enable cross-document checks only when requested. Use domain-specific structural checks for test reports.
A cheap reviewer can generate candidates, but evidence review and final delivery remain explicit steps.
Model/vendor selection belongs to the host; this toolkit prescribes roles, not brands.

## Measure a strategy

Record document profile, enabled checkers, prompt/schema/tool versions, stage durations, retries, cache
hits, candidates, confirmed/pending/rejected outcomes, reviewer feedback and missed issues.

Useful measures include confirmed-candidate precision, annotated recall, unresolved-location rate, output
rework rate, human review effort and elapsed time per document. Do not compare batches with different
scope/delivery modes as if they were controlled experiments.

## Promote cautiously

Build a small fixed evaluation set containing true issues, normal lookalikes and prior false positives.
Synthetic public cases test mechanisms, not real-world recall. Private annotated cases may be used locally
without being uploaded. Compare a candidate workflow with the current default on identical cases; promote
only if quality does not regress and the time/cost improvement justifies the change.

Start with deterministic rules and small JSONL records. Vector databases, reinforcement learning, contextual
bandits and automatic prompt optimization are unnecessary until the data shows a concrete need.
