# Amendment 1: how it was implemented (p01), 2026-10-16

Written on 2026-10-16 at about 12:30 EDT by the sole author (with Claude). It belongs with
`preregistration-amendment-2026-10-16.md`. Nothing beyond what that amendment's §0 lists had been
seen when this note was written. No control, null-perturbation or gpt-oss-20b label existed yet:
those runs had not started.

The amendment fixes the design. This note records how its rules were put into code, and the
places where the code departs from the wording, so that the confirmatory analysis has no
remaining freedom.

## Controls (amendment §1, A1)

- **Candidates:**
  - 8 OLMo 2 7B paraphrases (`ollama:olmo2:7b`, temperature 0.7, seeds 0-7, the prompt in
    `src/p01_dialect_llm_judges/controls.py`);
  - deterministic rewordings from 10 conservative rule families, such as *what is*/*what's*,
    *how to*/*how do you*, *X definition*/*definition of X* and an optional *the*, plus pairs of
    rules.
- **Selection:** minimize |token edit distance − the rewrite's|, then |length change − the
  rewrite's|. Ties go to the rule-based candidate, then the lowest seed. Tokens are compared
  without regard to case.
- **Departure: "contains a Multi-VALUE feature of the variety".** Multi-VALUE only applies
  features; it cannot detect them in arbitrary text. The exclusion is therefore implemented as
  follows. A candidate is excluded if it:
  1. is identical, as tokens, to the original, to any variety rewrite or to any single-feature
     ablation of the same query. An ablation applies exactly one Multi-VALUE feature;
  2. shares a change with the variety rewrite it is matched to: it adds a word that the rewrite
     adds, or it purely deletes a function word that the rewrite deletes (an article, copula,
     auxiliary, preposition or pronoun). Standard contractions are expanded first;
  3. differs from the original only in punctuation, which is the null perturbation's job.

  The proxy is conservative, and it misses features that only reorder words. The human meaning
  check (A2) is the backstop.
- **Need-changing controls are not re-chosen.** An item whose control the author labels as
  changing the need is excluded from the confirmatory analysis, which is the A2 exclusion rule.
  This keeps one fully blind labelling round. The code can re-choose controls
  (`--exclude-labels`), but the confirmatory analysis does not use that option.

## Null perturbation (§1)

The literal rule: *what is* becomes *what's* where it occurs (17 queries); otherwise a trailing
question mark is removed (7) or added (73). It is applied to all 97 queries and judged on all
970 items.

## Judging

- **Filter.** Every rewrite and control is judged with the filter set to none
  (`configs/full_rq1_v2.yaml`). The LLM and lexical filters are applied at analysis time, as the
  sensitivity analyses of A2. A filter applied before judging would leave gpt-oss-20b without
  labels for the rewrites it removes.
- **gpt-oss-20b settings.** At most 1,024 output tokens and `reasoning_effort: low`, sent through
  Ollama's OpenAI-compatible endpoint. Only the reply's content is parsed; reasoning text is not.
  - `make smoke-v2` checks these settings before the main run. If any pilot prompt fails to parse,
    a reply is truncated, or the median latency exceeds 30 s, it stops the queue
    (`scripts/smoke_gate.py`).
  - If the settings must change, the change is recorded here before any gpt-oss label is used.
- **Ensembles.** The primary ensemble is the median of the five judges. The median of the first
  four judges, taking the lower middle label on ties, is the sensitivity analysis.
- **Test-retest.** The same seeded 10% of original-query items, 97 items, is used for every
  judge. They are judged again after a restart of the Ollama server, with the cache bypassed
  (`make retest`).

## Confirmatory statistics (§2), where the amendment is silent

- **Point estimate.** DiD_{J,v} is the mean over items. The mean of per-query DiDs is reported
  beside it.
- **Unit of inference.** Inference is on per-query means, with the query as the unit:
  - the two-sided sign-flip permutation test (10,000 permutations; exact enumeration when there
    are at most 20 queries, e.g. Chicano English);
  - TOST and its 90% interval;
  - the minimum detectable effect, (z_0.975 + z_0.8) × SD(per-query DiD) / √queries.

  The 95% interval is a cluster bootstrap over queries (10,000 resamples).
- **Equivalence** is claimed only if the TOST p-value is below 0.05 and the realized minimum
  detectable effect is at most 0.1.
- **BH family.** The 30 contrasts of §2: the five varieties times the five judges and the
  five-judge median. Chicano English and the four-judge median are outside it.
- **Missing labels.** They are bounded as in §3, by recomputing with the missing label set to the
  original-query label, then 0, then 3 (`rq1_did_bounds.csv`). Parse-path counts per judge and
  condition are in `parse_paths.csv`.

## Erratum to the amendment's §0 (added 2026-10-16, about 16:50 EDT)

The amendment's §0 says the LLM filter "dropped 6 of the 390 variety rewrites" in the primary run.
That misreads `results/full-rq1/20261016T125015Z/variant_counts.csv`, the file §0 lists as seen. The
6 dropped rewrites are:
- 4 of the 390 variety rewrites: AAE 1, Indian 2, Nigerian 1;
- 2 of the 276 single-feature ablation rewrites, both `feat:one_relativizer`.

Nothing else about what had been seen changes. The amendment file is left as fingerprinted.

## RQ2 orderings and the noise floor (added 2026-10-16, about 17:10 EDT)

- **NIST orderings use condensed lists** (amendment §2). Unjudged passages are removed before
  scoring, and ideal DCG comes from the NIST labels: the same scoring as rq2_gaps'
  `nist/qrels_condensed` condition. The results are in the `*_vs_nist_condensed` columns of
  `rq2_rank_correlation.csv` and `rq2_significance.csv`. The older unjudged-as-non-relevant NIST
  columns are kept as the sensitivity analysis.
- **The noise floor** is the judge's ordering under the null-perturbed queries against its ordering
  under the original queries: `view == "null"` rows, `*_vs_judge_sae` columns. It comes from
  `configs/full_rq2_null.yaml` (`pool.null_view: true`).
- **Source of the confirmatory RQ2 orderings.** The `full-rq2` job now running started before the
  condensed columns existed. The confirmatory RQ2 orderings and significance tables therefore come
  from the `full-rq2-null` run, whose other rows are identical to a `full-rq2` run on the same
  labels (tests/test_plans.py). The RQ2 gaps and RQ3 tables are unaffected.

## Unplanned exposure to RQ2 output (disclosed 2026-10-17, about 06:15 EDT)

At about 06:12 EDT on 2026-10-17, a status check by Claude printed the last three lines of
`logs/full-rq2.log`, to confirm that the RQ2 judging run (`results/full-rq2/20261016T125208Z`) had
finished. The run's command-line summary at the end of that log includes headline values. The
line shown, truncated at 160 characters, was:

    tau_vs_nist: qwen2.5-14b|sae=0.7857, qwen2.5-14b|aave=0.7143, qwen2.5-14b|indian=0.6429, qwen2.5-14b|singapore=0.6429, qwen2.5-14b|nigerian=0.5714, qwen2.5-14b|

These are Kendall's τ between Qwen 2.5 14B's system ordering under each query view and the NIST
ordering. NIST is scored there with unjudged passages counted as non-relevant, which is the
sensitivity definition. The confirmatory definition uses condensed lists. Nothing else from
RQ2 or RQ3 was seen, and no file in the run directory was opened. No analysis decision was made
or changed after the exposure. The RQ2 analysis is the one fixed in amendment 1 and in the
section above. From now on, the progress of running jobs is checked only from their progress
lines and from the queue log's start and end lines.
