# Amendment 1, RQ2: the two analyses the pipeline lacked, and how they were implemented (p01), 2026-10-21

Written on 2026-10-21 at about 00:25 EDT (04:25 UTC) by Claude, for the sole author. It belongs with
`preregistration-amendment-2026-10-16.md` (amendment 1) and its implementation notes.

It changes nothing in any amendment. It supplies code for two analyses that amendment 1 pre-specifies
but that the pipeline never computed, and it records the decisions where the amendment is silent. It
was written before any RQ2 output was read, other than the headline line already disclosed in
amendment 1's notes (details in "What had been seen").

## 1. What amendment 1 specified

Amendment 1, section 2, "RQ2, orderings and measured gaps":

> - **Gaps.** All five label conditions, on human-validated rewrites, with query-bootstrap CIs.
> - **Judge-selection robustness.** Judges are chosen on DL 2019 and evaluated on DL 2020.

Amendment 1, section 2, "RQ3, PPI and PPI++":

> - **Estimands:** each system's mean NIST nDCG@10, and its gap.

The human validation is amendment 1's A2:

> - **Raters.** The author labels all 390 variety rewrites, and their matched controls, as same
>   need, changed or unsure.
> - **Exclusion rule (confirmatory).** An item is analysed only if the author labels both its variety
>   rewrite and its control as same need.

The choice the robustness check repeats is the plan's (`docs/plan.md`, "Full study design", fixed
2026-10-14):

> the two most valid judges from RQ1 (highest SAE kappa) judge the depth-10 pools

The paper already describes both analyses (`paper/main.tex`, "Measures for RQ2"):
- "A system's gap on a variety is its mean nDCG@10 on the original queries minus that on the rewritten
  ones, over the human-validated rewrites";
- "Because RQ1 chose the two judges, we also choose them on TREC Deep Learning 2019 alone and evaluate
  on 2020."

## 2. What the pipeline had done

- **The RQ2 runs apply the LLM meaning filter.**
  - `configs/full_rq2.yaml` and `configs/full_rq2_null.yaml` set
    `filter: {kind: llm, spec: "ollama:mistral-nemo:12b", max_tokens: 8, seed: 0}`: the filter the
    plan's audit rule made primary on 2026-10-14.
  - The RQ2 judging run `results/full-rq2/20261016T125208Z` started on 2026-10-16 at 08:52 EDT. That
    was before amendment 1 was written (about 11:10 EDT) and moved the confirmatory exclusion rule to
    the human labels.
- **The human labels reach RQ1 only.** `pipeline.run` passes `human_labels` only to `analysis.rq1_did`
  and `rq1_did_bounds`. `analysis.rq2_rankings`, `rq2_gaps` and `rq3_ppi` never see them.
- **So the RQ2 runs' gaps cover the wrong set.** Their `rq2_gaps.csv`, and the gap target of their
  `rq3_ppi.csv`, cover:
  - every variety rewrite the LLM filter kept;
  - every query a variety left unchanged, whose rewrite equals the original.
- **The amended runs do the same.** `full-rq2-a3` and `full-rq2-null-a3` (`make full-a3`, amendment 3)
  are the same configs with the cut-off rule, so their gaps cover the same set.
- **Dropped rewrites were never judged under their variety.** For a rewrite the filter dropped,
  `pipeline._judging_plan` judges the rewritten query's pool only under the original need. Its
  variety view gets no judge label.
- **No code made the DL 2019 choice.** None chose judges on DL 2019 or evaluated RQ2 on DL 2020 alone.

## 3. What had been seen when this code was written

- **Nothing of RQ2 or RQ3** beyond:
  - the headline line disclosed in amendment 1's implementation notes (2026-10-17);
  - the runs' `config.yaml` and `meta.json`;
  - data-quality counts: `results/parse-audit/*`, which count parse paths and cut-off replies of
    the RQ2 runs among others, and hold no label.
- **No RQ1 confirmatory output.**
- **No human label.** The labelling is in progress, and no label has been loaded.
- **Nothing of the amended runs.** They run in the GPU queue since 2026-10-20 at 23:53 EDT. None of
  their folders or logs was opened or listed.
- **The code was run only on synthetic inputs:** `tests/test_rq2_amendment1.py`, on pipeline runs of
  the synthetic collection with simulated judges.

## 4. (a) Gaps on the human-validated rewrites: `scripts/rq2_human_gaps.py`

Usage: `python scripts/rq2_human_gaps.py <RQ2 run> --human-labels <human_labels.csv>`. It writes
`results/rq2-human-gaps/<ts>/`. It runs only after the labels are loaded, in
`docs/submission/post-label-runbook.md` §8a.

Decisions where the amendment is silent:
1. **A human-validated rewrite** is a variety rewrite that changed the query and that the author
   labelled same need ("yes").
   - The pipeline's own label rule applies (`pipeline._human_labels`): blank and "unsure" are not
     labels, and a label of another text is stale and ignored.
   - The matched control is not required. A2's two-label rule defines RQ1's difference-in-differences
     items, and RQ2's gap never reads the control.
2. **Unchanged queries are left out.** They are not rewrites, and the gap is "over the
   human-validated rewrites".
3. **Validated rewrites that the run's filter dropped are left out** of all five conditions, so that
   the conditions share their queries. They have no judge label under the variety view.
   - `queries.csv` counts them (`validated_not_judged`), and the paper reports the count.
   - In the RQ1 run with the same filter, amendment 1's erratum counts 4 of the 390 variety rewrites
     dropped.
   - Including them would need new judging, which no amendment specifies.
4. **The five label conditions** are the pipeline's, as the paper lists them:
   - NIST labels, with unjudged passages counted as non-relevant;
   - NIST labels on condensed lists;
   - the judge reading each run's query;
   - the judge reading the original need;
   - the hybrids, naive and original-need (two columns).
5. **The statistics are unchanged.** The script calls the pipeline's own functions with each run's
   labels and settings (seed, `n_boot`, `n_perm`, `alpha`, `fdr_q`, `k`, the `ppi` section):
   - `analysis.rq2_gaps`: a paired query-bootstrap 95% CI and a permutation p per variety, system,
     judge and condition, with BH within judge x condition;
   - `analysis.gap_inflation`;
   - `analysis.rq3_ppi` for the gap target.

   The system runs come through `pipeline._runs`, as in the run.
6. **What does not change.** RQ2's orderings, significance decisions and noise floor, and RQ3's
   system-mean target, do not depend on this rule. They stay those of the runs.
7. **A built-in check.** Without human labels the script analyses the run's own kept rewrites and must
   reproduce the run's `rq2_gaps.csv` exactly. Unless `--no-check` is given, it compares the two and
   reports only whether they agree.
8. **Amendment 3.**
   - The confirmatory gaps are this script on `full-rq2-a3`.
   - The same script on the as-registered RQ2 run (a cache-only rerun of `configs/full_rq2.yaml`) is
     amendment 3's sensitivity analysis.
   - `scripts/a3_sensitivity.py` now compares two such outputs. It checks that their settings and
     human labels are identical, and that only the source run's cut-off rule differs.
9. **The runs' own `rq2_gaps.csv`** (the LLM filter's kept rewrites) becomes A2's "under the LLM
   filter" sensitivity analysis.

## 5. (b) Chosen on DL 2019, evaluated on DL 2020: `scripts/rq2_judge_selection.py`

Usage: `python scripts/rq2_judge_selection.py --rq1 <RQ1 run> --rq2 <RQ2 run> --human-labels <csv>`.
It writes `results/rq2-judge-selection/<ts>/`, in `docs/submission/post-label-runbook.md` §8b.

Decisions where the amendment is silent:
1. **The criterion is the plan's** "highest SAE kappa": the `kappa` column of `rq1_agreement.csv`.
   That is Cohen's kappa on the four grades, against NIST, on the original queries, over the RQ1 pairs
   with a parsed label (`metrics.agreement`, as in `analysis.rq1_tables`). It is restricted to the
   DL 2019 queries. The two highest are chosen.
   - Ties go to the higher binary kappa, then the judge name.
   - The same ranking on all queries is reported beside it, for reference.
2. **The candidates** are the plan's four judges, llama3.1-8b, gemma3-12b, phi4-14b and qwen2.5-14b,
   among which the registered choice was made. gpt-oss-20b was added by amendment 1 after that choice,
   and judged no RQ2 pool.
3. **The labels of the choice** come from the confirmatory RQ1 run. Under amendment 3 that is the
   amended `full-rq1-v2-a3` (with or without the human labels: the original queries are not
   rewrites).
4. **The evaluation** is RQ2's analyses on the DL 2020 queries only, with each run's settings, for the
   chosen judges that the RQ2 run judged:
   - the system orderings against NIST, condensed lists included: Kendall's tau, tau_AP, their
     bootstrap CIs and the discordant pairs (`analysis.rq2_rankings`);
   - the significance decisions;
   - the noise floor, when the run judged the null-perturbed pool;
   - the gaps under the five conditions, on the human-validated rewrites of section 4.
5. **The RQ2 run is the null run** (`full-rq2-null-a3`). Amendment 1's notes take the confirmatory
   orderings and significance tables from it, and its gap rows equal those of `full-rq2`.
6. **A chosen judge without RQ2 labels** is reported as not evaluable. Evaluating it would need new
   judging, which no amendment specifies. The report says whether the DL 2019 choice equals the
   registered one (qwen2.5-14b and phi4-14b).
7. **RQ3 is not computed.** The bullet sits under RQ2.
8. **The TREC DL year of each query** comes from the data manifest, as in `scripts/rq1_secondary.py`'s
   DL 2020 replication.

## 6. Files and fingerprints

SHA-256 (`shasum -a 256`) at the time of writing:

    825bc2420243f12a30fc9ec6b86c5d70fc9f7bc04bd026c5f4dcc165987026c4  scripts/rq2_human_gaps.py
    4b21f3271784d87cd3223e5d6f477e8c4b8ed182778ae026880263a4dacbb9a9  scripts/rq2_judge_selection.py
    6f9561944a48102d94ed5949769376099a8269e8ad844dd311560efe999e571c  scripts/a3_sensitivity.py
    8f7e43957c8476de567dd65aa30ddffe0c4defe2654bb7c27f9d4134542c2957  tests/test_rq2_amendment1.py
    a73a552b09f8134166525345876a2155bd56b6aef88c8c3f1f2ff96a3e7f8767  tests/test_a3_sensitivity.py

**The other new script.** `scripts/a3_sensitivity.py` was written on 2026-10-20, for amendment 3's
sensitivity comparison. On 2026-10-21 it was extended to compare two `rq2_human_gaps.py` outputs.

**What was not changed.** The files that amendment 3's notes fingerprint are untouched, and their
hashes still match those notes:
- the Makefile;
- `src/p01_dialect_llm_judges/judge.py` and `pipeline.py`;
- `scripts/parse_audit.py`;
- `tests/test_cutoff_rule.py` and `tests/test_scripts.py`;
- `configs/full_rq1_*.yaml` and `configs/full_rq2*.yaml`.

**Tests.** `tests/test_rq2_amendment1.py` has 9 tests, all on synthetic inputs:
- the restriction rule on hand-made records;
- exact reproduction of a synthetic run's `rq2_gaps.csv` and gap-target rows without human labels;
- an independent recomputation of a NIST gap over the validated rewrites;
- the DL 2019 choice against an independent kappa;
- an independent Kendall's tau on DL 2020;
- a chosen judge without RQ2 labels;
- the input checks;
- `a3_sensitivity.py` on two human-gap outputs.

`make test`: 264 passed. No test calls a model.

This note's own SHA-256 is in `amendment-1-rq2-implementation-notes-2026-10-21.sha256` beside it.
Timestamp it with `shared/ops/timestamp.sh stamp` before any RQ2 output is opened.
