# Evidence and review boundaries

## Findings

Each candidate needs a document ID, stable paragraph/image ID, quoted evidence, explanation,
recommendation and confidence. Separate:

- **confirmed**: directly supported by original text/image and the task's explicit policy;
- **pending**: an anomaly requiring a subject-matter expert, test evidence or user decision;
- **rejected**: OCR error, valid domain usage, legitimate historical date, style preference,
  incorrect location or a claim contradicted by context.

Do not count an unsupported suspicion as an error. Keep rejected cases and reasons to prevent
repeated false positives. Multiple locations remain separate occurrences; merge their explanations
only when the issue inventory and occurrence policy remain explicit.

## Text and logic

Check objective typos, omissions, duplication, broken sentences, inconsistent names/models,
numbering, units and contradictions. Pure style changes are optional suggestions.

For test reports, trace requirement → procedure → expected result → observed result → conclusion.
A capability missing from the record is not proof that the product lacks it; it means the current
report does not support the claim. Never invent measurements, successful test outcomes or missing
screenshots. Do not silently broaden a local test into performance, security or stability acceptance.

## Images and dates

OCR is only a candidate generator. Review the original image and surrounding caption/body text.
Do not confuse copyright years, version numbers, CVE identifiers, certificate validity, build
times or process start times with test execution dates. Third-party operating systems, tools and
integration products are not name mismatches merely because they differ from the product under test.

This release does not automate OCR or cropping. Cropping requires explicit task authorization,
a separable region, no loss of controls/evidence, updated display dimensions and inspection of
the actual embedded output. Otherwise comment and request a new screenshot.

## Locations

A paragraph ID + original-text anchor is the minimum reliable locator. Page numbers are optional
until verified against rendering. Do not use an assumed constant TOC offset: a table of contents
can itself be stale, and offsets may change across pages and sections. If exact mapping fails,
retain the stable locator and state that page mapping is unresolved.

## Human feedback

Historical AI output is not ground truth. Only reviewed outcomes belong in a trusted evaluation set.
Record accepted, accepted-after-edit, rejected and newly discovered missed findings separately.
