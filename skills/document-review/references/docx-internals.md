# DOCX invariants and safe editing

These are the upstream docx skill concepts used in the original work, restated as implementation
constraints. The full authoritative snapshot is in `vendor/anthropic-docx/SKILL.md`.

- A DOCX is an OPC ZIP package. Reject path traversal, absolute paths and symlink entries when reading.
- Visible sentences are commonly fragmented across `w:r/w:t`. Search a paragraph's logical text and
  map the match back to nodes; never replace only the first `w:t` or globally replace document text.
- `xml:space="preserve"` matters at run boundaries. Do not pretty-print or normalize unrelated XML.
- A native tracked replacement uses `w:del` containing `w:r/w:delText` for the old text and `w:ins`
  containing `w:r/w:t` for the new text, with IDs, author and date. A bare `delText` is insufficient.
- Preserve formatting on unaffected prefixes/suffixes. Existing revisions, fields, objects or complex
  runs require a specialized path; the current conservative editor refuses them rather than guessing.
- A deleted paragraph mark has special merge semantics. The simple text editor does not implement
  paragraph deletion/splitting, list renumbering or structural table edits.
- Comments require cross-linked parts plus visible range/reference markers in `document.xml`. This
  toolkit preserves and invokes the upstream helper for those parts, then adds anchors itself.
- TOC entries, hyperlinks and fields must be distinguished by XML, not visible text. The current text
  editor refuses those paragraphs. Never infer that identical visible text is the intended occurrence.
- Accept/reject helper behavior can differ for deleted paragraphs and auto-numbered lists. Inspect XML
  in addition to using conversion tools; an empty rendered bullet can be a view artifact.
- Structural validity is not visual correctness. Render/open the final output, inspect critical pages,
  and state if that was not possible.
- Real pagination and native field refresh belong to Word or a verified rendering engine. PDF text
  extraction can be garbled even when the PDF displays correctly; this is not a reason to invent pages.

The independent implementation adds stable IDs, exact-occurrence checks, source hashes, task packs,
machine-readable results and regression tests. It does not claim to reproduce every upstream feature.
