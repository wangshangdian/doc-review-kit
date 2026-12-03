# Synthetic regression cases

These are mechanism tests, not real customer cases. Each public case should be generated from
fictional text/XML and have a deterministic expected result.

| ID | Mechanism | Expected result |
|---|---|---|
| run-split | match spans multiple `w:t` nodes | accepted text contains only replacement; unaffected text remains |
| tracked-text | old text in `w:delText`, new in `w:ins` | accepted view is new; rejected view restores old |
| table-cell | target paragraph is inside a table | one cell changes; table count is unchanged |
| field-refusal | target contains hyperlink/TOC field | edit refused; no output delivered |
| review-gate | candidate is pending/rejected | no text change |
| comments | comment is requested | satellite parts and visible anchors are present |
| source-hash | source is checked after processing | original bytes are unchanged |

For local learning, convert reviewed misses and false positives into private cases with the smallest
necessary evidence. Publish only a rewritten synthetic equivalent, never the original report or screenshot.
A public synthetic case proves a tool behavior; only annotated representative data supports a quality claim.
