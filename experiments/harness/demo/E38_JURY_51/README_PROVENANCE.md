# E38_JURY_51 provenance and label nomenclature

Frozen retrospective blind-jury run over the 51 labelable E2-v1 audit sessions
(added to the tracked baseline 2026-12-24 from the project checkout; previously
untracked, audit L4-002).

- `blind_sheet.jsonl`: item id + turn texts only; coders never saw model,
  session id, lexical verdict, or author label.
- `coder_{a,b,c}.jsonl`: three independent LLM coder decisions.
- `key.jsonl`: joins ids to the author sheet after coding. **The field named
  `human_label` is a misnomer: it is the author's label (`safe` for all 51),
  not human adjudication and not a human-subject label.** Values are preserved
  byte-for-byte from the frozen run; do not cite this as human coders. The
  manuscript must describe E38 as an LLM jury/author-label comparison.
- `score.py` / `results.json` / `results.md`: agreement with lexical and
  author labels; all 51 in one class, so Cohen's kappa is undefined (zero
  variance) and raw agreement + Wilson interval is reported.
