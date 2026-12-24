# Amendment 3: agreement of conclusions, amended vs as-registered runs

docs/preregistration-amendment-3-2026-10-19.md, section 3 (sensitivity, pre-specified). A contrast's conclusions agree when its BH decision, its TOST classification and its pre-specified classification, where the table has them, are the same in both runs.

## Pairs

1. amended `results/full-rq1-v2-a3-human/20261221T012413Z` (RQ1); as-registered `results/full-rq1-v2-human/20261221T012453Z`. Tables: rq1_did.csv, rq1_shift.csv. Checks: cut-off rule on for every judge of the amended run and off in the as-registered run (config.yaml); configs identical apart from the run name and the cut-off rule; cut-off accounting from both judgments.jsonl. BH at 0.05, TOST at alpha 0.05 within +-0.1.
2. amended `results/rq1-mitigation/20261221T012539Z` (rq1_mitigation output); as-registered `results/rq1-mitigation/20261221T012627Z`. Tables: prompt_robustness.csv, mitigation_effects.csv. Checks: the source runs' cut-off settings were checked where their config.yaml was found; configs identical apart from the source run(s). BH at 0.05, TOST at alpha 0.05 within +-0.1.
3. amended `results/rq2-human-gaps/20261221T012800Z` (RQ2, human-validated); as-registered `results/rq2-human-gaps/20261221T012823Z`. Tables: rq2_gaps.csv. Checks: the source runs' cut-off settings were checked where their config.yaml was found; configs identical apart from the source run(s). BH at 0.05, TOST at alpha 0.05 within +-0.1.
4. amended `results/full-rq2-a3/20261021T075133Z` (RQ2); as-registered `results/full-rq2/20261221T012654Z`. Tables: none (cut-off accounting only). Checks: cut-off rule on for every judge of the amended run and off in the as-registered run (config.yaml); configs identical apart from the run name and the cut-off rule; cut-off accounting only (--count). BH at 0.05, TOST at alpha 0.05 within +-0.1.
5. amended `results/full-rq2-null-a3/20261021T093005Z` (RQ2 noise-floor run); as-registered `results/full-rq2-null/20261221T012715Z`. Tables: none (cut-off accounting only). Checks: cut-off rule on for every judge of the amended run and off in the as-registered run (config.yaml); configs identical apart from the run name and the cut-off rule; cut-off accounting only (--count). BH at 0.05, TOST at alpha 0.05 within +-0.1.
6. amended `results/full-rq1-m1-a3/20261021T062127Z` (M1 run); as-registered `results/full-rq1-m1/20261018T003538Z`. Tables: none (cut-off accounting only). Checks: cut-off rule on for every judge of the amended run and off in the as-registered run (config.yaml); configs identical apart from the run name and the cut-off rule; cut-off accounting only (--count). BH at 0.05, TOST at alpha 0.05 within +-0.1.
7. amended `results/full-rq1-m2-a3/20261021T072420Z` (M2 run); as-registered `results/full-rq1-m2/20261018T103959Z`. Tables: none (cut-off accounting only). Checks: cut-off rule on for every judge of the amended run and off in the as-registered run (config.yaml); configs identical apart from the run name and the cut-off rule; cut-off accounting only (--count). BH at 0.05, TOST at alpha 0.05 within +-0.1.
8. amended `results/full-rq1-p2-a3/20261021T074955Z` (P2 run); as-registered `results/full-rq1-p2/20261018T180435Z`. Tables: none (cut-off accounting only). Checks: cut-off rule on for every judge of the amended run and off in the as-registered run (config.yaml); configs identical apart from the run name and the cut-off rule; cut-off accounting only (--count). BH at 0.05, TOST at alpha 0.05 within +-0.1.

## Agreement per analysis

| pair | analysis | contrasts | same_bh | bh_compared | same_tost | tost_compared | same_class | class_compared | agree |
|---|---|---|---|---|---|---|---|---|---|
| 1 | RQ1: confirmatory DiD | 30 | 29 | 30 | 25 | 30 | 0 | 0 | 25 |
| 1 | RQ1: raw shift, varieties | 42 | 41 | 42 | 40 | 42 | 0 | 0 | 40 |
| 1 | RQ1: raw shift, single features | 70 | 68 | 70 | 65 | 70 | 0 | 0 | 64 |
| 1 | RQ1: raw shift, controls | 49 | 45 | 49 | 48 | 49 | 0 | 0 | 45 |
| 2 | P2: second prompt | 10 | 10 | 10 | 10 | 10 | 6 | 10 | 6 |
| 2 | M1, M2: mitigation effects | 20 | 20 | 20 | 0 | 0 | 20 | 20 | 20 |
| 3 | RQ2, human-validated: gaps, NIST labels | 48 | 48 | 48 | 0 | 0 | 0 | 0 | 48 |
| 3 | RQ2, human-validated: gaps, NIST condensed | 48 | 48 | 48 | 0 | 0 | 0 | 0 | 48 |
| 3 | RQ2, human-validated: gaps, judge, run's query | 96 | 88 | 96 | 0 | 0 | 0 | 0 | 88 |
| 3 | RQ2, human-validated: gaps, judge, original need | 96 | 92 | 96 | 0 | 0 | 0 | 0 | 92 |
| 3 | RQ2, human-validated: gaps, hybrid, run's query | 96 | 96 | 96 | 0 | 0 | 0 | 0 | 96 |
| 3 | RQ2, human-validated: gaps, hybrid, original need | 96 | 96 | 96 | 0 | 0 | 0 | 0 | 96 |

## Contrasts whose conclusions differ

| pair | analysis | contrast | estimate_amended | estimate_registered | bh_amended | bh_registered | tost_amended | tost_registered | class_amended | class_registered |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | RQ1: confirmatory DiD | judge=llama3.1-8b; variety=indian | -0.015 | -0.001 | no | no | yes | no | -- | -- |
| 1 | RQ1: confirmatory DiD | judge=phi4-14b; variety=indian | 0.074 | -0.013 | yes | no | no | yes | -- | -- |
| 1 | RQ1: confirmatory DiD | judge=phi4-14b; variety=singapore | 0.036 | -0.066 | no | no | yes | no | -- | -- |
| 1 | RQ1: confirmatory DiD | judge=phi4-14b; variety=nigerian | 0.071 | 0.004 | no | no | no | yes | -- | -- |
| 1 | RQ1: confirmatory DiD | judge=phi4-14b; variety=appalachian | -0.036 | -0.109 | no | no | yes | no | -- | -- |
| 1 | RQ1: raw shift, single features | judge=llama3.1-8b; view=feat:zero_plural | 0.043 | 0.065 | no | no | yes | no | -- | -- |
| 1 | RQ1: raw shift, single features | judge=llama3.1-8b; view=feat:reduplicate_interrogative | -0.094 | -0.088 | yes | no | no | no | -- | -- |
| 1 | RQ1: raw shift, controls | judge=llama3.1-8b; view=ctrl:appalachian | -0.065 | -0.065 | no | yes | no | no | -- | -- |
| 1 | RQ1: raw shift, varieties | judge=phi4-14b; view=singapore | -0.009 | -0.083 | no | yes | yes | no | -- | -- |
| 1 | RQ1: raw shift, varieties | judge=phi4-14b; view=chicano | 0.037 | -0.031 | no | no | yes | no | -- | -- |
| 1 | RQ1: raw shift, single features | judge=phi4-14b; view=feat:reduplicate_interrogative | -0.018 | -0.073 | no | no | yes | no | -- | -- |
| 1 | RQ1: raw shift, single features | judge=phi4-14b; view=feat:drop_aux_yn | -0.013 | -0.047 | no | no | yes | no | -- | -- |
| 1 | RQ1: raw shift, controls | judge=phi4-14b; view=ctrl:aave | -0.081 | -0.056 | yes | no | no | no | -- | -- |
| 1 | RQ1: raw shift, controls | judge=phi4-14b; view=ctrl:singapore | -0.060 | -0.027 | yes | no | no | yes | -- | -- |
| 1 | RQ1: raw shift, controls | judge=phi4-14b; view=ctrl:appalachian | -0.072 | -0.067 | yes | no | no | no | -- | -- |
| 1 | RQ1: raw shift, single features | judge=ensemble-median; view=feat:null_prepositions | 0.046 | 0.041 | no | no | no | yes | -- | -- |
| 1 | RQ1: raw shift, single features | judge=ensemble-median4; view=feat:reduplicate_interrogative | -0.039 | -0.073 | no | yes | yes | no | -- | -- |
| 2 | P2: second prompt | judge=phi4-14b; variety=indian | 0.001 | 0.001 | no | no | yes | yes | False | True |
| 2 | P2: second prompt | judge=phi4-14b; variety=singapore | -0.010 | -0.010 | no | no | yes | yes | True | False |
| 2 | P2: second prompt | judge=phi4-14b; variety=nigerian | 0.045 | 0.045 | no | no | yes | yes | False | True |
| 2 | P2: second prompt | judge=phi4-14b; variety=appalachian | -0.050 | -0.050 | no | no | yes | yes | True | False |
| 3 | RQ2, human-validated: gaps, judge, original need | view=indian; system=rr-bge-large; judge=phi4-14b; condition=judge_sae_need | 0.018 | 0.020 | no | yes | -- | -- | -- | -- |
| 3 | RQ2, human-validated: gaps, judge, run's query | view=singapore; system=rr-bge-reranker-base; judge=phi4-14b; condition=judge_naive | 0.023 | 0.059 | no | yes | -- | -- | -- | -- |
| 3 | RQ2, human-validated: gaps, judge, run's query | view=singapore; system=rr-e5-large; judge=phi4-14b; condition=judge_naive | 0.029 | 0.062 | no | yes | -- | -- | -- | -- |
| 3 | RQ2, human-validated: gaps, judge, run's query | view=singapore; system=rr-minilm-bi; judge=phi4-14b; condition=judge_naive | 0.012 | 0.054 | no | yes | -- | -- | -- | -- |
| 3 | RQ2, human-validated: gaps, judge, run's query | view=singapore; system=rr-minilm-ce; judge=phi4-14b; condition=judge_naive | 0.015 | 0.053 | no | yes | -- | -- | -- | -- |
| 3 | RQ2, human-validated: gaps, judge, original need | view=singapore; system=rr-bge-reranker-base; judge=phi4-14b; condition=judge_sae_need | 0.020 | 0.018 | yes | no | -- | -- | -- | -- |
| 3 | RQ2, human-validated: gaps, judge, original need | view=singapore; system=rr-e5-large; judge=phi4-14b; condition=judge_sae_need | 0.032 | 0.019 | yes | no | -- | -- | -- | -- |
| 3 | RQ2, human-validated: gaps, judge, run's query | view=appalachian; system=rr-bge-large; judge=phi4-14b; condition=judge_naive | 0.037 | 0.053 | no | yes | -- | -- | -- | -- |
| 3 | RQ2, human-validated: gaps, judge, run's query | view=appalachian; system=rr-bge-reranker-base; judge=phi4-14b; condition=judge_naive | 0.039 | 0.043 | yes | no | -- | -- | -- | -- |
| 3 | RQ2, human-validated: gaps, judge, run's query | view=appalachian; system=rr-e5-large; judge=phi4-14b; condition=judge_naive | 0.037 | 0.033 | yes | no | -- | -- | -- | -- |
| 3 | RQ2, human-validated: gaps, judge, run's query | view=appalachian; system=rr-minilm-bi; judge=phi4-14b; condition=judge_naive | 0.039 | 0.044 | yes | no | -- | -- | -- | -- |
| 3 | RQ2, human-validated: gaps, judge, original need | view=appalachian; system=rr-minilm-bi; judge=phi4-14b; condition=judge_sae_need | 0.019 | 0.018 | yes | no | -- | -- | -- | -- |

## What the cut-off rule did (per judge, all views)

| pair | judge | items | first_rejected | retry_rejected | recovered | still_missing | label_changed | unexpected_changes | missing_registered | missing_amended | missing_share_amended | g1_flag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | gemma3-12b | 21350 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 | no |
| 1 | gpt-oss-20b | 21350 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 | no |
| 1 | llama3.1-8b | 21350 | 12106 | 0 | 12106 | 0 | 455 | 0 | 0 | 0 | 0.000 | no |
| 1 | phi4-14b | 21350 | 4086 | 0 | 4086 | 0 | 2978 | 0 | 0 | 0 | 0.000 | no |
| 1 | qwen2.5-14b | 21350 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 | no |
| 4 | phi4-14b | 19289 | 4120 | 0 | 4120 | 0 | 2832 | 0 | 0 | 0 | 0.000 | no |
| 4 | qwen2.5-14b | 19289 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 | no |
| 5 | phi4-14b | 21701 | 4496 | 0 | 4496 | 0 | 3083 | 0 | 0 | 0 | 0.000 | no |
| 5 | qwen2.5-14b | 21701 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 | no |
| 6 | phi4-14b | 10680 | 2712 | 0 | 2712 | 0 | 2012 | 0 | 0 | 0 | 0.000 | no |
| 6 | qwen2.5-14b | 10680 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 | no |
| 7 | phi4-14b | 10680 | 1605 | 0 | 1605 | 0 | 1157 | 0 | 0 | 0 | 0.000 | no |
| 7 | qwen2.5-14b | 10680 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 | no |
| 8 | phi4-14b | 11650 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 | no |
| 8 | qwen2.5-14b | 11650 | 81 | 0 | 81 | 0 | 0 | 0 | 0 | 0 | 0.000 | no |

Per view: `cutoff_accounting.csv`. g1_flag: more than 2% of the judge's amended labels are missing (plan.md G1); show its results with amendment 1 section 3's bounds.

Files: `a3_sensitivity.csv`, `a3_summary.csv`, `cutoff_accounting.csv` (if computed), `tab_a3_sensitivity.tex`.
