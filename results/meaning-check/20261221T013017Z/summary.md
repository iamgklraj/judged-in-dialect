# Meaning check scores (analysis plan amendment 1, A2)

- Author: 779 of 779 items labelled (variety rewrites 390 of 390, controls 389 of 389). yes = same need, no = changed. An unlabelled item is excluded like an unsure one.
- Inputs and their SHA-256: `config.yaml`. No model was called.

## The author's labels

Share changed: of the labelled items, with an exact (Clopper-Pearson) 95% CI.

| kind | variety | items | same_need | changed | unsure | unlabelled | share changed | 95% CI |
|---|---|---|---|---|---|---|---|---|
| variety | aave | 73 | 71 | 2 | 0 | 0 | 0.027 | [0.003, 0.095] |
| variety | indian | 90 | 87 | 3 | 0 | 0 | 0.033 | [0.007, 0.094] |
| variety | singapore | 90 | 73 | 16 | 1 | 0 | 0.178 | [0.105, 0.273] |
| variety | nigerian | 64 | 58 | 6 | 0 | 0 | 0.094 | [0.035, 0.193] |
| variety | appalachian | 57 | 52 | 5 | 0 | 0 | 0.088 | [0.029, 0.193] |
| variety | chicano | 16 | 15 | 1 | 0 | 0 | 0.062 | [0.002, 0.302] |
| variety | all | 390 | 356 | 33 | 1 | 0 | 0.085 | [0.059, 0.117] |
| control | aave | 73 | 60 | 13 | 0 | 0 | 0.178 | [0.098, 0.285] |
| control | indian | 90 | 71 | 19 | 0 | 0 | 0.211 | [0.132, 0.310] |
| control | singapore | 89 | 71 | 18 | 0 | 0 | 0.202 | [0.124, 0.301] |
| control | nigerian | 64 | 54 | 10 | 0 | 0 | 0.156 | [0.078, 0.269] |
| control | appalachian | 57 | 48 | 9 | 0 | 0 | 0.158 | [0.075, 0.279] |
| control | chicano | 16 | 14 | 2 | 0 | 0 | 0.125 | [0.016, 0.383] |
| control | all | 389 | 318 | 71 | 0 | 0 | 0.183 | [0.145, 0.225] |
| all | all | 779 | 674 | 104 | 1 | 0 |  |  |

## Cohen's kappa (95% percentile bootstrap CI over items; 10000 resamples, seed 0)

| comparison | method | items | agreement | kappa | CI | boot_undefined |
|---|---|---|---|---|---|---|
| audit | unsure_as_category | 50 | 0.940 | 0.545 | [-0.016, 1.000] | 48 |
| audit | unsure_dropped | 49 | 0.959 | 0.647 | [0.000, 1.000] | 152 |
| filter:llm | unsure_dropped | 389 | 0.905 | -0.019 | [-0.035, -0.005] | 0 |
| filter:lexical | unsure_dropped | 389 | 0.895 | 0.081 | [-0.042, 0.218] | 0 |

### The author (rows) against the LLM audit (columns)

Labels by an LLM (Claude), not a human. Of the 50 audit items, 50 on the sheets.

| author | same_need | changed | unsure | unlabelled |
|---|---|---|---|---|
| same_need | 45 | 0 | 1 | 0 |
| changed | 2 | 2 | 0 | 0 |
| unsure | 0 | 0 | 0 | 0 |
| unlabelled | 0 | 0 | 0 | 0 |

### The author (rows) against the filter `llm` (columns)

`results/full-rq1-v2-a3-llmfilter/20261221T012851Z/variants.jsonl`. Of the variety rewrites on the sheets, 390 matched.

| author | kept | dropped |
|---|---|---|
| same_need | 352 | 4 |
| changed | 33 | 0 |
| unsure | 1 | 0 |
| unlabelled | 0 | 0 |

### The author (rows) against the filter `lexical` (columns)

`results/full-rq1-v2-a3-lexical/20261221T012934Z/variants.jsonl`. Of the variety rewrites on the sheets, 390 matched.

| author | kept | dropped |
|---|---|---|
| same_need | 345 | 11 |
| changed | 30 | 3 |
| unsure | 1 | 0 |
| unlabelled | 0 | 0 |

## Confirmatory pairs (rewrite and control both labelled same need)

| variety | family | rewrites | pairs | confirmatory_pairs | excluded |
|---|---|---|---|---|---|
| aave | confirmatory | 73 | 73 | 59 | 14 |
| indian | confirmatory | 90 | 90 | 68 | 22 |
| singapore | confirmatory | 90 | 89 | 58 | 31 |
| nigerian | confirmatory | 64 | 64 | 51 | 13 |
| appalachian | confirmatory | 57 | 57 | 44 | 13 |
| chicano | descriptive | 16 | 16 | 13 | 3 |
| all |  | 390 | 389 | 293 | 96 |

Confirmatory family (aave, indian, singapore, nigerian, appalachian): 280 pairs; all varieties: 293. `rq1_did` analyses these queries when `human_labels:` points to these labels. The reasons for each exclusion are in `confirmatory.csv`.
