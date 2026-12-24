# Meaning check (author labels; analysis plan amendment 1, A2)

`meaning_check.csv` holds 779 (original query, rewritten query) pairs: the 390 English-variety
rewrites that changed their query and the 389 standard-English rewrites matched to them as
controls (`scripts/make_meaning_sheet.py`, shuffled with seed 0). Which rows are which, and the
variety of each, is hidden, so that the label is about meaning, not about who is said to speak
this way.

**Task:** for each row, fill `same_need`:

- `yes`: a passage that answers the original query would answer the rewrite equally well.
  Grammar, spelling, word order and dialect features don't matter.
- `no`: the rewrite asks for something else, or drops or changes a key term or constraint.
  Examples: number, negation, a different entity, "what" turned into "who".
- `unsure`: can't tell (say why in `notes`). Mark it sparingly: an item marked unsure is
  not analysed.

`same_need` is about the information need, not about grammar or dialect. A rewrite that
reads as non-standard, ungrammatical or awkward is `yes` if it asks for the same thing.

Open `meaning_check.csv` in any spreadsheet and save it as CSV, keeping the same columns. Don't change
the item numbers or the query texts. Two rows can show the same pair; label each row on its
own. While labelling, don't open `meaning_check_key.json`, which names the variety and type of each
item, `controls.jsonl` or `variants_multivalue.jsonl`, any filter decision
(`audit/llm_filter.jsonl`, a run's `variants.jsonl`) or any judge output (`results/`). The
labels must be blind to the variety, to the filters and to every judge.

**Second rater:** `volunteer_100.csv` is a stratified random 100 of the same items (seed 0;
strata: variety x rewrite type), in the same format. The volunteer gets only that file and
this README.

**Afterwards:**

    python3 scripts/make_meaning_sheet.py data/processed/trec-dl-2019-2020 \
        --load data/processed/trec-dl-2019-2020/meaning_check/meaning_check.csv

writes `human_labels.csv` (qid, view, same_need, ...). The confirmatory analysis reads it
through `human_labels:` in `configs/full_rq1_v2.yaml`: an item is analysed only if its variety
rewrite and its control are both labelled `yes`. `--load .../volunteer_<n>.csv` writes the
volunteer's labels to `volunteer_labels.csv`, for Cohen's kappa.

Controls labelled `no` can be chosen again:
`make controls CONTROLS_FLAGS="--exclude-labels data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv"`.
Then `--skip-labelled .../human_labels.csv --name meaning_check_round2` writes a sheet of the
new controls only, and `--load meaning_check.csv --load meaning_check_round2.csv` merges both rounds.
A round-2 sheet holds only controls, so it is not blind to the rewrite type.
