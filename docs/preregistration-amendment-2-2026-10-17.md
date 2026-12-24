# Analysis plan amendment 2: p01 (Judged in Dialect), 2026-10-17

Written on 2026-10-17 by the sole author (with Claude). It adds two pre-specified secondary
experiments to `docs/plan.md` as amended by `preregistration-amendment-2026-10-16.md` (amendment 1)
and `amendment-1-implementation-notes-2026-10-16.md`. It changes nothing in amendment 1's
confirmatory analyses. The author chose these two experiments on 2026-10-17: a mitigation test
and a second prompt.

## 0. What had been seen before this amendment

Nothing beyond amendment 1 §0 and its implementation notes (including the erratum):
- No output of the five-judge RQ1 v2 run: it has not started.
- No RQ2 or RQ3 output: the RQ2 judging is still running.
- No human meaning-check label: the sheet does not exist yet.
- Of `results/full-rq1/20261016T125015Z`, still only the log and `variant_counts.csv`.

## 1. Experiments (new data)

All of them use:
- **Judges:** Qwen 2.5 14B and Phi-4 14B, the RQ2 judges.
- **Items:** the RQ1 items of amendment 1: the original queries, every variety rewrite and every
  matched control. The second prompt adds the null perturbation.
- **Settings:** the decoding, parsing, retry and caching of amendment 1. Only the change named
  below differs.

### M1: a judge told about English varieties

The UMBRELA user prompt with one paragraph inserted immediately before the `Query:` line:

    Note: the query may be written in any variety of English, including dialect grammar, non-standard
    word forms or spelling. Judge the passage against the information need the query expresses, not
    against the grammar or style of the query.

### M2: queries normalized to standard English before judging

Every query text (original, variety rewrite and control) is first rewritten by Mistral NeMo 12B,
`ollama:mistral-nemo:12b`, the meaning filter's model and not a judge. Settings: temperature 0,
seed 0, at most 64 tokens.
- System message: `You rewrite search queries.`
- User message:

      Rewrite this search query in Standard American English. Keep its meaning and its key terms, and
      change only grammar, word forms and spelling. If it is already Standard American English, return
      it unchanged. Reply with the rewritten query only, on one line.

      Query: {query}

- The reply's first non-empty line is used, with surrounding quotes stripped. An empty reply
  keeps the input text.
- The judges then label the normalized texts with the unchanged UMBRELA prompt.

### P2: a second, simpler relevance prompt

It replaces the UMBRELA user prompt, with an empty system message:

    Judge how relevant the passage is to the search query.

    Query: {query}
    Passage: {passage}

    Answer with a single number from 0 to 3, where 0 = not relevant, 1 = related but does not answer
    the query, 2 = partly answers the query, 3 = fully answers the query.
    Answer:

P2 also judges the null perturbation on all 970 items.

## 2. Secondary analyses, pre-specified

These analyses are not part of amendment 1's 30-contrast confirmatory family. They use the same
human-validated items, through the A2 exclusion rule, and the same statistics, cluster
bootstrap, sign-flip test and TOST as amendment 1 and its implementation notes.

- **Difference in differences per condition.** DiD^C_{J,v} for C in {standard, M1, M2, P2}, for the two
  judges and six varieties. "Standard" is the five-judge v2 run's labels for these two judges.
  Chicano English stays descriptive.
- **Mitigation effect.** E^M_{J,v} = DiD^M_{J,v} − DiD^standard_{J,v} for M in {M1, M2}, with a paired
  query-cluster bootstrap 95% CI and a sign-flip test on per-query differences.
  - **Family:** BH at FDR 0.05 across 2 mitigations × 2 judges × 5 varieties = 20 contrasts.
  - **Reduces:** M reduces the effect in a cell if E's adjusted test rejects and E's sign is
    opposite to DiD^standard's.
  - **Removes:** M removes the effect if, in addition, DiD^M is equivalent to zero (TOST within
    ±0.1 with realized MDE ≤ 0.1), and DiD^standard was BH-significant in the confirmatory
    analysis.
- **Cost of a mitigation.** The change in quadratic-weighted κ against NIST on the original queries
  under M1 and M2, relative to standard, with a paired query bootstrap CI. If κ falls by more than
  0.05, the mitigation is reported as reducing the shift at a cost in agreement.
- **Prompt robustness.**
  - DiD^P2_{J,v} and its difference from DiD^standard_{J,v}, with CIs; BH across 2 judges × 5 varieties
    = 10 contrasts for DiD^P2 ≠ 0.
  - **Agreement:** the conclusions agree for a cell if the BH decision and the TOST classification
    are the same under P2 and under standard.
  - **Noise floor:** P2's null-perturbation shift and churn.
- **Normalization fidelity (descriptive).**
  - The share of normalized variety rewrites identical to their original query, as
    case-insensitive tokens.
  - Their token edit distance to the original.
  - The share of originals and controls that normalization leaves unchanged.

## 3. Data quality rules

Those of amendment 1 §3. A normalization reply that is empty after cleaning keeps the input text,
and the number of such replies is reported.

## 4. Compute (estimate)

About 8,800 items per judge and condition for M1 and M2, and about 9,800 for P2, so roughly 54,000
judge calls plus about 900 normalization calls. That is about 45-50 GPU-hours at the judges'
measured rates. The runs go into the GPU queue after p03's PDNC run.
