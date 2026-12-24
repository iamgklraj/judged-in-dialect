# Analysis plan amendment 1: p01 (Judged in Dialect), 2026-10-16

Written on 2026-10-16 at about 11:10 EDT by the sole author (with Claude). It amends
`docs/plan.md` ("Full study design", fixed 2026-10-14). It answers the simulated pre-submission
review (`docs/review/editorial_decision.md`), whose items A1-A3 the author adopted on 2026-10-16.

**Registration:** the author is to post this file to OSF, or another time-stamped public archive,
as a registration amendment. Its SHA-256 is recorded in `docs/preregistration-amendment-2026-10-16.sha256`.

## 0. What had been seen before this amendment

**Seen:**
- **Pilot** (`results/pilot-dl19/20261014T022751Z`, TREC DL 2019, 3 varieties, 2 judges): all
  outputs. They were reported on 2026-10-14.
- **Unfiltered full RQ1 run** (`results/full-rq1-nofilter/20261014T181702Z`):
  - `rq1_agreement.csv`, used to choose the RQ2/RQ3 judges (qwen2.5-14b and phi4-14b, the two
    highest agreements on the original queries);
  - `rq1_shift.csv`, printed while table generation was tested on 2026-10-15. It showed significant
    negative mean shifts for Appalachian English for three judges and the median, and equivalence
    within ±0.1 for most other cells.
- **Primary full RQ1 run** (`results/full-rq1/20261016T125015Z`, LLM filter, finished 08:52):
  only the log and `variant_counts.csv`, which hold filter retention and no judge labels. The
  filter dropped 6 of the 390 variety rewrites.

**Not seen:** no other output of the primary run, and nothing from RQ2/RQ3, which are running.

## 1. Design additions (new data)

### A1: standard-English controls and a null perturbation
- **Matched control.** Each rewritten (query, variety) pair gets one standard-English control
  rewrite of the same original query, matched on the amount of surface change. Candidates are
  generated two ways:
  - eight paraphrases from a local model whose family is neither a judge nor the filter (OLMo 2),
    at temperature 0.7 under a fixed paraphrase prompt;
  - rule-based standard-English rewordings (synonym substitution, optional function words,
    reordering).

  The selected candidate minimizes |token edit distance − that of the variety rewrite|, then
  |length change − that of the variety rewrite|. Candidates that contain a Multi-VALUE feature
  of the variety, or that the author's human check (A2) marks as need-changing, are excluded.
- **Null perturbation.** Each of the 97 original queries gets one deterministic surface change
  that leaves its meaning intact: a trailing question mark, or "what is" → "what's" when present.
  It is judged on all 970 items. It gives the noise floor for shifts and churn.
- **Test-retest.** A random 10% of original-query items per judge are re-judged in a fresh Ollama
  process with the cache bypassed.

### A2: human meaning check
- **Raters.** The author labels all 390 variety rewrites, and their matched controls, as same
  need, changed or unsure. The author labels blind to the variety, to the filter decisions and to
  every judge output. One volunteer double-labels a random stratified 100 of them.
- **Reported.** Cohen's κ with a CI; per-variety exact CIs on the share of changed needs; and
  confusion matrices against the LLM audit and against both filters.
- **Exclusion rule (confirmatory).** An item is analysed only if the author labels both its variety
  rewrite and its control as same need.
- **Sensitivity.** The same analyses on all rewrites, under the LLM filter, and under the lexical
  filter.

### Fifth judge
gpt-oss-20b, OpenAI's open-weight model, is added as a fifth judge. It runs locally under the same
prompt and settings. With five judges the median is well defined. The four-judge median of the
first runs is reported as a sensitivity analysis, using the lower middle value on ties.

### Removed
The nugget-based RAG evaluation is removed from this paper and becomes future work.

## 2. Confirmatory analyses

### RQ1, label shift beyond plain rewording
- **Estimand.** For judge J and variety v:

      DiD_{J,v} = mean over human-validated items of [Δ_{J,v}(q,d) − Δ_{J,ctrl(v)}(q,d)]

  Here Δ is the label under the rewrite minus the label under the original query, on the same
  passage.
- **Scope.** The five varieties with at least 57 rewritten queries (AAE, Indian, Singapore,
  Nigerian, Appalachian), times six judges (the five models and their median). That is 30
  contrasts.
- **Inference.**
  - A 95% query-cluster bootstrap CI (10,000 resamples).
  - A two-sided query-level sign-flip permutation test (10,000 permutations).
  - Benjamini–Hochberg at a false discovery rate of 0.05 across the 30 contrasts.
  - TOST equivalence: the 90% CI lies within ±0.1 label units. On the 0-3 scale that means one item
    in ten moves one grade.
- **Power** (from the pilot's query-level SD of per-query mean shifts: median 0.249, maximum
  0.372). At 80% power the two-sided minimum detectable shift is 0.073-0.092 at the median SD,
  and 0.110-0.138 at the maximum SD, for the 57-90 queries per variety. The SD of the
  difference-in-differences may be up to √2 larger. A cell whose realized minimum detectable
  effect exceeds 0.1 is reported, but no equivalence is claimed for it.
- **Chicano English** (16 queries; detectable shift 0.17-0.26) is descriptive only. Its inference
  uses the exact sign-flip test.

### RQ1, agreement with NIST (secondary)
- Quadratic-weighted κ per judge and view, on identical items.
- The difference between variety and original, with a paired query-cluster bootstrap CI.
- Also reported: unweighted and binary κ, signed bias against NIST, 4×4 transition matrices, and
  Kendall's τ_b between judge labels and NIST grades.

### RQ2, orderings and measured gaps
- **Orderings.** τ and τ_AP between NIST and judge orderings, with query-bootstrap CIs and counts
  of discordant pairs.
  - NIST orderings use condensed lists, which drop unjudged passages.
  - The noise floor is the judge's ordering under the null-perturbed queries.
  - Also reported: agreement of pairwise significance decisions, and the number of decisions that
    flip.
- **Gaps.** All five label conditions, on human-validated rewrites, with query-bootstrap CIs.
- **Judge-selection robustness.** Judges are chosen on DL 2019 and evaluated on DL 2020.

### RQ3, PPI and PPI++
- **Estimands:** each system's mean NIST nDCG@10, and its gap.
- **Setup:** n ∈ {5, 10, 20} labelled queries over 500 splits, at nominal 90% coverage.
- **Reported:** bias, RMSE, coverage with its Monte Carlo SE, and the width ratio against
  NIST-only intervals.

## 3. Data quality rules

- **Parse failures.** A reply that is still unparseable after one retry is missing. Its effect is
  bounded by re-analysing with the missing label set to the item's original-query label, then to
  0, then to 3. Parse-path counts are reported per judge and condition.
- **Quantization and reproducibility.** Model tags, digests, quantization, Ollama version, context
  length, seed, hardware and run dates go in a reproducibility table.

## 4. Exploratory, labelled as such

These analyses are exploratory:
- the single-feature ablations, where cells whose minimum detectable effect exceeds 0.1 are
  descriptive;
- Δ by NIST grade, and Δ reweighted to the pools;
- the churn breakdowns;
- cumulative-link mixed models with random intercepts for query and passage;
- variety effects adjusted for intensity, and the subset of common queries;
- a replication on TREC DL 2020 alone;
- an optional 8-bit re-judge subset.
