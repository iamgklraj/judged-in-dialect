# RQ1 mitigations and prompt robustness (analysis plan amendment 2, section 2)

- runs: standard: `results/full-rq1-v2-a3-human/20261221T012413Z` (full-rq1-v2-a3-human); M1: `results/full-rq1-m1-a3/20261021T062127Z` (full-rq1-m1-a3); M2: `results/full-rq1-m2-a3/20261021T072420Z` (full-rq1-m2-a3); P2: `results/full-rq1-p2-a3/20261021T074955Z` (full-rq1-p2-a3)
- judges: phi4-14b, qwen2.5-14b; 970 RQ1 pairs over 97 queries
- exclusion rule (amendment 1, A2): human labels `data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv` (from --human-labels): 778 labels, 674 same need, 0 ignored as stale (checked against the standard run's texts).
- items: the standard run's, in every condition (its changed flags and the exclusion rule), never the normalized texts'. Under M2 a rewrite normalized to the normalized original keeps its items, with a label shift of 0. An item needs its three labels under the condition.
- statistics: 10,000 query resamples (seed 0), percentile 95% CIs; sign-flip tests on per-query means (10,000 flips, exact for at most 20 queries); TOST within +-0.1 with the realized MDE <= 0.1; BH at 0.05.
- families (realized sizes): mitigation effects 20 contrasts; DiD^P2 10; the standard condition's confirmatory family 30 (amendment 1). Chicano English is descriptive.
- the standard condition reproduces the standard run's confirmatory rq1_did.csv: yes: the 42 cells of `results/full-rq1-v2-a3-human/20261221T012413Z/rq1_did.csv` are reproduced exactly
- input checks: M1 judged the standard run's texts; P2 judged the standard run's texts; M2 judged the normalized standard texts of `data/processed/trec-dl-2019-2020/normalized/normalization.jsonl`

## Difference in differences per condition

DiD [95% CI] on the standard items. *: BH-significant (standard: amendment 1's confirmatory family; P2: BH across its 2 judges x 5 varieties; M1, M2: the same within-condition BH, not a pre-specified test). †: equivalent to 0. Every column, Chicano English included, is in `did_by_condition.csv`.

| judge | variety | standard | M1 | M2 | P2 |
|---|---|---|---|---|---|
| phi4-14b | aave | 0.046 [0.003, 0.090]† | 0.041 [0.000, 0.081]† | -0.002 [-0.066, 0.053]† | 0.012 [-0.036, 0.063]† |
| phi4-14b | indian | 0.074 [0.028, 0.125]* | 0.071 [0.026, 0.118]* | 0.062 [0.003, 0.128] | 0.001 [-0.053, 0.059]† |
| phi4-14b | singapore | 0.036 [-0.016, 0.098]† | 0.038 [-0.010, 0.084]† | -0.012 [-0.097, 0.064] | -0.010 [-0.071, 0.050]† |
| phi4-14b | nigerian | 0.071 [0.012, 0.143] | 0.067 [0.018, 0.120] | 0.049 [-0.010, 0.114] | 0.045 [-0.008, 0.102]† |
| phi4-14b | appalachian | -0.036 [-0.084, 0.014]† | 0.009 [-0.048, 0.068]† | 0.025 [-0.025, 0.075]† | -0.050 [-0.100, 0.000]† |
| qwen2.5-14b | aave | -0.042 [-0.108, 0.025] | -0.022 [-0.075, 0.029]† | -0.012 [-0.086, 0.056] | -0.051 [-0.108, 0.007] |
| qwen2.5-14b | indian | -0.022 [-0.085, 0.038]† | -0.009 [-0.063, 0.046]† | 0.004 [-0.054, 0.065]† | -0.012 [-0.082, 0.057] |
| qwen2.5-14b | singapore | -0.007 [-0.076, 0.062]† | 0.038 [-0.026, 0.109]† | 0.005 [-0.076, 0.076] | 0.062 [0.002, 0.128] |
| qwen2.5-14b | nigerian | 0.012 [-0.039, 0.069]† | 0.025 [-0.033, 0.096]† | 0.033 [-0.012, 0.082]† | 0.047 [-0.006, 0.102]† |
| qwen2.5-14b | appalachian | -0.145 [-0.209, -0.084]* | -0.136 [-0.195, -0.080]* | -0.023 [-0.073, 0.025]† | -0.134 [-0.196, -0.068]* |

## Mitigation effects E = DiD^M - DiD^standard

Paired query-cluster bootstrap CI, sign-flip p on per-query differences, BH across the 20 contrasts. reduces: BH rejects and E's sign is opposite to DiD^standard's; removes: also DiD^M equivalent to 0 and DiD^standard BH-significant in the confirmatory analysis.

| mitigation | judge | variety | queries | did_standard | did_mitigation | E [95% CI] | p | p_bh | conclusion |
|---|---|---|---|---|---|---|---|---|---|
| M1 | phi4-14b | aave | 59 | 0.046 | 0.041 | -0.005 [-0.044, 0.032] | 0.858 | 0.991 | no reduction |
| M1 | phi4-14b | indian | 68 | 0.074 | 0.071 | -0.003 [-0.041, 0.034] | 0.941 | 0.991 | no reduction |
| M1 | phi4-14b | singapore | 58 | 0.036 | 0.038 | 0.002 [-0.045, 0.045] | 1.000 | 1.000 | no reduction |
| M1 | phi4-14b | nigerian | 51 | 0.071 | 0.067 | -0.004 [-0.047, 0.035] | 0.926 | 0.991 | no reduction |
| M1 | phi4-14b | appalachian | 44 | -0.036 | 0.009 | 0.045 [-0.007, 0.098] | 0.123 | 0.614 | no reduction |
| M1 | phi4-14b | chicano | 13 | 0.108 | 0.054 | -0.054 [-0.123, 0.023] | 0.266 | nan | descriptive |
| M1 | qwen2.5-14b | aave | 59 | -0.042 | -0.022 | 0.020 [-0.022, 0.068] | 0.440 | 0.914 | no reduction |
| M1 | qwen2.5-14b | indian | 68 | -0.022 | -0.009 | 0.013 [-0.024, 0.049] | 0.534 | 0.914 | no reduction |
| M1 | qwen2.5-14b | singapore | 58 | -0.007 | 0.038 | 0.045 [0.003, 0.086] | 0.052 | 0.348 | no reduction |
| M1 | qwen2.5-14b | nigerian | 51 | 0.012 | 0.025 | 0.014 [-0.022, 0.049] | 0.528 | 0.914 | no reduction |
| M1 | qwen2.5-14b | appalachian | 44 | -0.145 | -0.136 | 0.009 [-0.034, 0.050] | 0.757 | 0.991 | no reduction |
| M1 | qwen2.5-14b | chicano | 13 | -0.015 | 0.000 | 0.015 [-0.015, 0.046] | 0.625 | nan | descriptive |
| M2 | phi4-14b | aave | 59 | 0.046 | -0.002 | -0.047 [-0.122, 0.015] | 0.209 | 0.835 | no reduction |
| M2 | phi4-14b | indian | 68 | 0.074 | 0.062 | -0.012 [-0.059, 0.038] | 0.684 | 0.978 | no reduction |
| M2 | phi4-14b | singapore | 58 | 0.036 | -0.012 | -0.048 [-0.145, 0.034] | 0.338 | 0.914 | no reduction |
| M2 | phi4-14b | nigerian | 51 | 0.071 | 0.049 | -0.022 [-0.092, 0.045] | 0.594 | 0.914 | no reduction |
| M2 | phi4-14b | appalachian | 44 | -0.036 | 0.025 | 0.061 [0.009, 0.111] | 0.035 | 0.348 | no reduction |
| M2 | phi4-14b | chicano | 13 | 0.108 | 0.015 | -0.092 [-0.154, -0.031] | 0.031 | nan | descriptive |
| M2 | qwen2.5-14b | aave | 59 | -0.042 | -0.012 | 0.031 [-0.029, 0.092] | 0.353 | 0.914 | no reduction |
| M2 | qwen2.5-14b | indian | 68 | -0.022 | 0.004 | 0.026 [-0.041, 0.093] | 0.464 | 0.914 | no reduction |
| M2 | qwen2.5-14b | singapore | 58 | -0.007 | 0.005 | 0.012 [-0.086, 0.103] | 0.838 | 0.991 | no reduction |
| M2 | qwen2.5-14b | nigerian | 51 | 0.012 | 0.033 | 0.022 [-0.049, 0.090] | 0.591 | 0.914 | no reduction |
| M2 | qwen2.5-14b | appalachian | 44 | -0.145 | -0.023 | 0.123 [0.043, 0.198] | 0.006 | 0.114 | no reduction |
| M2 | qwen2.5-14b | chicano | 13 | -0.015 | -0.023 | -0.008 [-0.031, 0.015] | 1.000 | nan | descriptive |

## Cost of a mitigation: QWK against NIST on the original queries

| mitigation | judge | items | qwk_standard | qwk_mitigation | delta [95% CI] | falls > 0.05 |
|---|---|---|---|---|---|---|
| M1 | phi4-14b | 970 | 0.629 | 0.620 | -0.009 [-0.028, 0.009] | no |
| M1 | qwen2.5-14b | 970 | 0.586 | 0.594 | 0.008 [-0.012, 0.030] | no |
| M2 | phi4-14b | 970 | 0.629 | 0.609 | -0.021 [-0.061, 0.009] | no |
| M2 | qwen2.5-14b | 970 | 0.586 | 0.587 | 0.001 [-0.038, 0.029] | no |

## Prompt robustness (P2)

BH across 2 judges x 5 varieties for DiD^P2; agree: the same BH decision (standard: confirmatory) and the same TOST classification; agree_within: with standard's BH within the same 10 cells.

| judge | variety | did_standard | DiD^P2 [95% CI] | p_bh_p2 | P2 - standard [95% CI] | agree | agree_within |
|---|---|---|---|---|---|---|---|
| phi4-14b | aave | 0.046 | 0.012 [-0.036, 0.063] | 0.879 | -0.034 [-0.080, 0.014] | yes | yes |
| phi4-14b | indian | 0.074 | 0.001 [-0.053, 0.059] | 1.000 | -0.072 [-0.118, -0.026] | no | no |
| phi4-14b | singapore | 0.036 | -0.010 [-0.071, 0.050] | 0.879 | -0.047 [-0.107, 0.009] | yes | yes |
| phi4-14b | nigerian | 0.071 | 0.045 [-0.008, 0.102] | 0.236 | -0.025 [-0.080, 0.025] | no | no |
| phi4-14b | appalachian | -0.036 | -0.050 [-0.100, 0.000] | 0.234 | -0.014 [-0.068, 0.039] | yes | yes |
| phi4-14b | chicano | 0.108 | 0.015 [-0.054, 0.085] | nan | -0.092 [-0.138, -0.054] | -- | -- |
| qwen2.5-14b | aave | -0.042 | -0.051 [-0.108, 0.007] | 0.234 | -0.008 [-0.061, 0.044] | yes | yes |
| qwen2.5-14b | indian | -0.022 | -0.012 [-0.082, 0.057] | 0.879 | 0.010 [-0.038, 0.059] | no | no |
| qwen2.5-14b | singapore | -0.007 | 0.062 [0.002, 0.128] | 0.234 | 0.069 [0.017, 0.122] | no | no |
| qwen2.5-14b | nigerian | 0.012 | 0.047 [-0.006, 0.102] | 0.234 | 0.035 [-0.002, 0.073] | yes | yes |
| qwen2.5-14b | appalachian | -0.145 | -0.134 [-0.196, -0.068] | 0.005 | 0.011 [-0.048, 0.073] | yes | yes |
| qwen2.5-14b | chicano | -0.015 | -0.031 [-0.100, 0.031] | nan | -0.015 [-0.085, 0.046] | -- | -- |

## Noise floor: the null perturbation

| condition | judge | queries | items | mean_delta | ci_lo | ci_hi | churn | churn_ci_lo | churn_ci_hi |
|---|---|---|---|---|---|---|---|---|---|
| P2 | phi4-14b | 97 | 970 | -0.001 | -0.019 | 0.018 | 0.061 | 0.044 | 0.079 |
| P2 | qwen2.5-14b | 97 | 970 | -0.013 | -0.030 | 0.002 | 0.052 | 0.037 | 0.067 |
| standard | phi4-14b | 97 | 970 | 0.005 | -0.014 | 0.026 | 0.076 | 0.060 | 0.094 |
| standard | qwen2.5-14b | 97 | 970 | -0.005 | -0.022 | 0.011 | 0.051 | 0.036 | 0.066 |

## Normalization fidelity (descriptive)

0 of 1068 normalization records had a reply that was empty after cleaning (they keep the input text). Records: `data/processed/trec-dl-2019-2020/normalized/normalization.jsonl`.

| kind | view | n | unchanged | identical_to_original | identical_to_normalized_original | edit_to_original_mean | input_edit_to_original_mean | empty_replies |
|---|---|---|---|---|---|---|---|---|
| original | sae | 97 | 0.402 | 0.402 | nan | 1.381 | 0.000 | 0 |
| variety | aave | 73 | 0.110 | 0.151 | 0.247 | 2.274 | 2.192 | 0 |
| variety | indian | 90 | 0.067 | 0.144 | 0.289 | 2.233 | 2.544 | 0 |
| variety | singapore | 90 | 0.078 | 0.111 | 0.289 | 2.678 | 2.111 | 0 |
| variety | nigerian | 64 | 0.062 | 0.141 | 0.328 | 2.391 | 1.953 | 0 |
| variety | appalachian | 57 | 0.105 | 0.211 | 0.316 | 2.018 | 1.684 | 0 |
| variety | chicano | 16 | 0.062 | 0.188 | 0.375 | 1.688 | 1.125 | 0 |
| variety | pooled | 390 | 0.082 | 0.149 | 0.295 | 2.315 | 2.097 | 0 |
| control | ctrl:aave | 73 | 0.370 | 0.055 | 0.110 | 3.137 | 2.849 | 0 |
| control | ctrl:indian | 90 | 0.456 | 0.067 | 0.111 | 3.089 | 2.956 | 0 |
| control | ctrl:singapore | 89 | 0.404 | 0.034 | 0.090 | 2.989 | 2.697 | 0 |
| control | ctrl:nigerian | 64 | 0.500 | 0.000 | 0.109 | 3.047 | 2.656 | 0 |
| control | ctrl:appalachian | 57 | 0.439 | 0.105 | 0.123 | 2.561 | 2.263 | 0 |
| control | ctrl:chicano | 16 | 0.500 | 0.000 | 0.125 | 3.125 | 2.562 | 0 |
| control | pooled | 389 | 0.434 | 0.049 | 0.108 | 2.992 | 2.710 | 0 |

Files: `did_by_condition.csv`, `mitigation_effects.csv`, `qwk_cost.csv`, `prompt_robustness.csv`, `noise_floor.csv`, `normalization_fidelity.csv`, `did_bounds.csv`, `parse_paths.csv`, `summary.md`. The null perturbation's view is named `null`, which pandas reads as NaN by default: use `pd.read_csv(path, keep_default_na=False, na_values=[""])`.
