# Data licence

`LICENSE` (MIT License) covers the code. It does not cover the data in this package,
which are released on the terms below.

- **Query rewrites: non-commercial research use only.** The English-variety rewrites
  (Multi-VALUE), the standard-English controls and the null edits
  (`data/processed/*/variants_multivalue.jsonl`, `controls*.jsonl`, `views/`, and their copies in
  the saved runs) are derived from MS MARCO queries. MS MARCO's terms apply to them, and no more
  permissive licence is granted for them. Microsoft's terms (read 2026-10-16): the data are
  "intended for non-commercial research purposes only ... made available free of charge without
  extending any license or other intellectual property rights", and Microsoft "may not own the
  underlying rights in the documents". The same terms apply wherever another file repeats MS
  MARCO text (queries in the run and judge files, passages quoted in judge replies).
- **MS MARCO passage text is not included.** The package holds passage IDs; `make data`
  (`scripts/prepare_trec_dl.py`) regenerates the text from `ir_datasets`, under Microsoft's terms.
- **TREC Deep Learning relevance judgments** (qrels, NIST) are public.
- **UMBRELA prompt** (`configs/prompts/`): Apache License 2.0; its notice is in
  `configs/prompts/NOTICE.md`.
- **Our other derived data** (judge labels, meaning labels, system runs and the other outputs of
  the saved runs): Creative Commons Attribution 4.0 International (CC BY 4.0,
  https://creativecommons.org/licenses/by/4.0/), except where an upstream licence says otherwise.
