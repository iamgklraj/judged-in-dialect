# Rewrite audit (author labels)

`audit.csv` holds 50 (original query, rewritten query) pairs: a stratified 10% sample of
the Multi-VALUE rewrites, at least 8 per variety (seed 0, `scripts/make_audit.py`). The
variety is hidden so that the label is about meaning, not about who is said to speak this way.

**Task:** for each row, fill `same_need`:

- `yes`: a passage that answers the original query would answer the rewrite equally well.
  Grammar, spelling, word order and dialect features don't matter.
- `no`: the rewrite asks for something else, or drops or changes a key term or constraint.
  Examples: number, negation, a different entity, "what" turned into "who".
- `unsure`: can't tell (excluded from kappa; say why in `notes`).

Open `audit.csv` in any spreadsheet and save it as CSV, keeping the same columns. While
labelling, don't open `audit_key.json`, which names the variety of each item, or
`llm_filter.jsonl`, which holds the LLM filter's decisions. The configuration of the LLM
filter was fixed in `docs/plan.md` before any label existed.

**Afterwards:** `python3 scripts/make_audit.py data/processed/trec-dl-2019-2020 --score`
prints agreement and Cohen's kappa for the lexical filter and for the LLM filter. The one
with the higher kappa becomes the primary filter, and the others serve as sensitivity
analyses.
