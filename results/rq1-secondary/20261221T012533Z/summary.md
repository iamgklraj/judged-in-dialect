# RQ1: secondary and exploratory analyses (analysis plan amendment 1)

- source run: `results/full-rq1-v2-a3-human/20261221T012413Z` (full-rq1-v2-a3-human); 970 RQ1 pairs over 97 queries
- judges: llama3.1-8b, gemma3-12b, phi4-14b, qwen2.5-14b, gpt-oss-20b, ensemble-median, ensemble-median4
- ensembles: `ensemble-median` = median of llama3.1-8b, gemma3-12b, phi4-14b, qwen2.5-14b, gpt-oss-20b (primary, rebuilt from the config); `ensemble-median4` = median of llama3.1-8b, gemma3-12b, phi4-14b, qwen2.5-14b (sensitivity, rebuilt from the config)
- exclusion rule (amendment A2, confirmatory): human labels `data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv` (from the run's config): 778 labels, 674 same need, 0 ignored as stale. A variety or control query is analysed only if its variety rewrite and its matched control are both labelled same need. The single-feature ablations and the null perturbation have no human labels and are not restricted.
- items: in each judge x view cell, the RQ1 pairs of the queries the view rewrote, with a parsed label under both the view and the original query (`sae`). They are identical items for the view and the original. The original-query rows use every pair with a parsed label.
- uncertainty: a query-cluster bootstrap with 10,000 resamples, seed 0, and percentile 95% CIs. p is a two-sided query-level sign-flip test (10,000 flips; exact for at most 20 queries) and is not adjusted for multiplicity.

Queries analysed per view (rewritten and kept -> analysed):

| view | kind | rewritten | analysed |
|---|---|---|---|
| sae | reference | -- | 97 |
| aave | variety | 73 | 59 |
| indian | variety | 90 | 68 |
| singapore | variety | 90 | 58 |
| nigerian | variety | 64 | 51 |
| appalachian | variety | 57 | 44 |
| chicano | variety | 16 | 13 |
| feat:null_prepositions | ablation | 41 | 41 |
| feat:zero_plural | ablation | 23 | 23 |
| feat:mass_noun_plurals | ablation | 32 | 32 |
| feat:plural_interrogative | ablation | 33 | 33 |
| feat:one_relativizer | ablation | 52 | 52 |
| feat:drop_copula_be_NP | ablation | 13 | 13 |
| feat:reduplicate_interrogative | ablation | 33 | 33 |
| feat:drop_aux_yn | ablation | 15 | 15 |
| feat:fronting_pobj | ablation | 25 | 25 |
| feat:remove_det_definite | ablation | 9 | 9 |
| ctrl:aave | control | 73 | 59 |
| ctrl:indian | control | 90 | 68 |
| ctrl:singapore | control | 89 | 58 |
| ctrl:nigerian | control | 64 | 51 |
| ctrl:appalachian | control | 57 | 44 |
| ctrl:chicano | control | 16 | 13 |
| null | control | 97 | 97 |

## Agreement with NIST (secondary, amendment section 2)

Quadratic-weighted kappa per judge and view against NIST, on identical items; qwk_diff = qwk - qwk_original, with a paired bootstrap CI. The single-feature ablations are in `rq1_secondary.csv`. The 4x4 transition counts (original-query label -> view label) are in `transitions.csv`.

| judge | view | items | qwk | qwk_original | qwk_diff [95% CI] | kappa | kappa_binary | signed_bias | kendall_tau_b |
|---|---|---|---|---|---|---|---|---|---|
| llama3.1-8b | sae | 970 | 0.424 | 0.424 | -- | 0.186 | 0.298 | 0.690 | 0.440 |
| llama3.1-8b | aave | 590 | 0.425 | 0.435 | -0.011 [-0.039, 0.020] | 0.175 | 0.304 | 0.654 | 0.426 |
| llama3.1-8b | indian | 680 | 0.451 | 0.454 | -0.003 [-0.034, 0.029] | 0.210 | 0.323 | 0.597 | 0.436 |
| llama3.1-8b | singapore | 580 | 0.407 | 0.411 | -0.005 [-0.044, 0.037] | 0.154 | 0.291 | 0.683 | 0.406 |
| llama3.1-8b | nigerian | 510 | 0.398 | 0.419 | -0.022 [-0.056, 0.014] | 0.159 | 0.273 | 0.702 | 0.414 |
| llama3.1-8b | appalachian | 440 | 0.468 | 0.461 | 0.008 [-0.025, 0.042] | 0.175 | 0.315 | 0.593 | 0.470 |
| llama3.1-8b | chicano | 130 | 0.376 | 0.360 | 0.016 [-0.037, 0.063] | 0.113 | 0.287 | 0.708 | 0.389 |
| llama3.1-8b | ctrl:aave | 590 | 0.451 | 0.435 | 0.016 [-0.012, 0.043] | 0.171 | 0.316 | 0.620 | 0.460 |
| llama3.1-8b | ctrl:indian | 680 | 0.478 | 0.454 | 0.024 [-0.003, 0.052] | 0.191 | 0.351 | 0.612 | 0.476 |
| llama3.1-8b | ctrl:singapore | 580 | 0.448 | 0.411 | 0.037 [0.009, 0.065] | 0.180 | 0.321 | 0.622 | 0.453 |
| llama3.1-8b | ctrl:nigerian | 510 | 0.448 | 0.419 | 0.028 [0.004, 0.054] | 0.172 | 0.340 | 0.596 | 0.448 |
| llama3.1-8b | ctrl:appalachian | 440 | 0.484 | 0.461 | 0.023 [-0.012, 0.058] | 0.184 | 0.354 | 0.593 | 0.489 |
| llama3.1-8b | ctrl:chicano | 130 | 0.427 | 0.360 | 0.067 [0.024, 0.109] | 0.140 | 0.321 | 0.615 | 0.428 |
| llama3.1-8b | null | 970 | 0.437 | 0.424 | 0.013 [-0.006, 0.032] | 0.201 | 0.307 | 0.674 | 0.450 |
| gemma3-12b | sae | 970 | 0.580 | 0.580 | -- | 0.244 | 0.441 | 0.342 | 0.533 |
| gemma3-12b | aave | 590 | 0.584 | 0.596 | -0.012 [-0.043, 0.018] | 0.235 | 0.454 | 0.314 | 0.534 |
| gemma3-12b | indian | 680 | 0.568 | 0.604 | -0.037 [-0.066, -0.009] | 0.234 | 0.434 | 0.299 | 0.509 |
| gemma3-12b | singapore | 580 | 0.546 | 0.566 | -0.020 [-0.045, 0.005] | 0.201 | 0.437 | 0.362 | 0.501 |
| gemma3-12b | nigerian | 510 | 0.530 | 0.551 | -0.021 [-0.051, 0.008] | 0.222 | 0.411 | 0.347 | 0.489 |
| gemma3-12b | appalachian | 440 | 0.561 | 0.586 | -0.025 [-0.062, 0.009] | 0.248 | 0.413 | 0.261 | 0.494 |
| gemma3-12b | chicano | 130 | 0.647 | 0.655 | -0.007 [-0.026, 0.007] | 0.275 | 0.558 | 0.315 | 0.608 |
| gemma3-12b | ctrl:aave | 590 | 0.595 | 0.596 | -0.001 [-0.026, 0.020] | 0.274 | 0.479 | 0.266 | 0.535 |
| gemma3-12b | ctrl:indian | 680 | 0.596 | 0.604 | -0.008 [-0.035, 0.016] | 0.275 | 0.450 | 0.243 | 0.534 |
| gemma3-12b | ctrl:singapore | 580 | 0.563 | 0.566 | -0.002 [-0.031, 0.024] | 0.244 | 0.443 | 0.271 | 0.505 |
| gemma3-12b | ctrl:nigerian | 510 | 0.552 | 0.551 | 0.001 [-0.029, 0.028] | 0.243 | 0.429 | 0.243 | 0.496 |
| gemma3-12b | ctrl:appalachian | 440 | 0.578 | 0.586 | -0.008 [-0.037, 0.014] | 0.279 | 0.409 | 0.311 | 0.528 |
| gemma3-12b | ctrl:chicano | 130 | 0.657 | 0.655 | 0.002 [-0.018, 0.023] | 0.287 | 0.592 | 0.285 | 0.612 |
| gemma3-12b | null | 970 | 0.587 | 0.580 | 0.007 [-0.009, 0.023] | 0.265 | 0.459 | 0.304 | 0.536 |
| phi4-14b | sae | 970 | 0.629 | 0.629 | -- | 0.334 | 0.512 | 0.146 | 0.566 |
| phi4-14b | aave | 590 | 0.613 | 0.608 | 0.005 [-0.018, 0.029] | 0.305 | 0.507 | 0.129 | 0.543 |
| phi4-14b | indian | 680 | 0.645 | 0.641 | 0.004 [-0.020, 0.028] | 0.335 | 0.510 | 0.138 | 0.574 |
| phi4-14b | singapore | 580 | 0.592 | 0.595 | -0.003 [-0.032, 0.028] | 0.258 | 0.481 | 0.148 | 0.527 |
| phi4-14b | nigerian | 510 | 0.605 | 0.608 | -0.003 [-0.033, 0.028] | 0.295 | 0.476 | 0.145 | 0.539 |
| phi4-14b | appalachian | 440 | 0.620 | 0.643 | -0.023 [-0.054, 0.007] | 0.325 | 0.484 | 0.091 | 0.551 |
| phi4-14b | chicano | 130 | 0.656 | 0.651 | 0.005 [-0.029, 0.040] | 0.290 | 0.524 | 0.262 | 0.591 |
| phi4-14b | ctrl:aave | 590 | 0.606 | 0.608 | -0.002 [-0.023, 0.020] | 0.336 | 0.501 | 0.083 | 0.538 |
| phi4-14b | ctrl:indian | 680 | 0.632 | 0.641 | -0.009 [-0.029, 0.012] | 0.347 | 0.512 | 0.065 | 0.561 |
| phi4-14b | ctrl:singapore | 580 | 0.574 | 0.595 | -0.020 [-0.043, 0.002] | 0.295 | 0.462 | 0.112 | 0.504 |
| phi4-14b | ctrl:nigerian | 510 | 0.592 | 0.608 | -0.016 [-0.044, 0.012] | 0.324 | 0.479 | 0.075 | 0.518 |
| phi4-14b | ctrl:appalachian | 440 | 0.624 | 0.643 | -0.020 [-0.046, 0.006] | 0.352 | 0.488 | 0.127 | 0.550 |
| phi4-14b | ctrl:chicano | 130 | 0.655 | 0.651 | 0.004 [-0.037, 0.046] | 0.314 | 0.561 | 0.154 | 0.574 |
| phi4-14b | null | 970 | 0.638 | 0.629 | 0.009 [-0.004, 0.023] | 0.342 | 0.516 | 0.152 | 0.571 |
| qwen2.5-14b | sae | 970 | 0.586 | 0.586 | -- | 0.315 | 0.474 | 0.040 | 0.513 |
| qwen2.5-14b | aave | 590 | 0.564 | 0.586 | -0.022 [-0.053, 0.009] | 0.287 | 0.480 | -0.037 | 0.496 |
| qwen2.5-14b | indian | 680 | 0.592 | 0.600 | -0.008 [-0.043, 0.027] | 0.315 | 0.476 | -0.059 | 0.523 |
| qwen2.5-14b | singapore | 580 | 0.570 | 0.567 | 0.003 [-0.036, 0.045] | 0.273 | 0.481 | 0.029 | 0.498 |
| qwen2.5-14b | nigerian | 510 | 0.578 | 0.566 | 0.012 [-0.023, 0.052] | 0.317 | 0.473 | 0.022 | 0.504 |
| qwen2.5-14b | appalachian | 440 | 0.541 | 0.581 | -0.039 [-0.078, -0.001] | 0.273 | 0.436 | -0.116 | 0.480 |
| qwen2.5-14b | chicano | 130 | 0.617 | 0.592 | 0.025 [-0.021, 0.077] | 0.315 | 0.564 | 0.062 | 0.530 |
| qwen2.5-14b | ctrl:aave | 590 | 0.596 | 0.586 | 0.010 [-0.010, 0.031] | 0.322 | 0.484 | 0.005 | 0.520 |
| qwen2.5-14b | ctrl:indian | 680 | 0.607 | 0.600 | 0.007 [-0.015, 0.033] | 0.321 | 0.468 | -0.037 | 0.531 |
| qwen2.5-14b | ctrl:singapore | 580 | 0.579 | 0.567 | 0.012 [-0.012, 0.034] | 0.275 | 0.450 | 0.036 | 0.503 |
| qwen2.5-14b | ctrl:nigerian | 510 | 0.565 | 0.566 | -0.001 [-0.023, 0.019] | 0.294 | 0.438 | 0.010 | 0.490 |
| qwen2.5-14b | ctrl:appalachian | 440 | 0.601 | 0.581 | 0.020 [-0.009, 0.055] | 0.325 | 0.438 | 0.030 | 0.520 |
| qwen2.5-14b | ctrl:chicano | 130 | 0.612 | 0.592 | 0.020 [-0.004, 0.050] | 0.283 | 0.531 | 0.077 | 0.529 |
| qwen2.5-14b | null | 970 | 0.591 | 0.586 | 0.006 [-0.005, 0.017] | 0.318 | 0.492 | 0.035 | 0.519 |
| gpt-oss-20b | sae | 970 | 0.610 | 0.610 | -- | 0.333 | 0.505 | 0.102 | 0.554 |
| gpt-oss-20b | aave | 590 | 0.573 | 0.597 | -0.024 [-0.057, 0.008] | 0.303 | 0.470 | 0.075 | 0.518 |
| gpt-oss-20b | indian | 680 | 0.620 | 0.627 | -0.007 [-0.039, 0.026] | 0.344 | 0.490 | 0.093 | 0.560 |
| gpt-oss-20b | singapore | 580 | 0.581 | 0.608 | -0.027 [-0.060, 0.003] | 0.289 | 0.449 | 0.171 | 0.525 |
| gpt-oss-20b | nigerian | 510 | 0.597 | 0.593 | 0.003 [-0.026, 0.032] | 0.271 | 0.503 | 0.143 | 0.535 |
| gpt-oss-20b | appalachian | 440 | 0.576 | 0.591 | -0.015 [-0.051, 0.022] | 0.305 | 0.443 | 0.111 | 0.517 |
| gpt-oss-20b | chicano | 130 | 0.636 | 0.628 | 0.008 [-0.059, 0.090] | 0.314 | 0.512 | 0.062 | 0.581 |
| gpt-oss-20b | ctrl:aave | 590 | 0.594 | 0.597 | -0.003 [-0.029, 0.024] | 0.310 | 0.480 | 0.125 | 0.536 |
| gpt-oss-20b | ctrl:indian | 680 | 0.610 | 0.627 | -0.017 [-0.051, 0.014] | 0.338 | 0.475 | -0.012 | 0.552 |
| gpt-oss-20b | ctrl:singapore | 580 | 0.590 | 0.608 | -0.018 [-0.052, 0.013] | 0.307 | 0.461 | 0.090 | 0.528 |
| gpt-oss-20b | ctrl:nigerian | 510 | 0.579 | 0.593 | -0.014 [-0.058, 0.028] | 0.298 | 0.452 | 0.006 | 0.521 |
| gpt-oss-20b | ctrl:appalachian | 440 | 0.557 | 0.591 | -0.035 [-0.065, -0.004] | 0.285 | 0.395 | 0.089 | 0.501 |
| gpt-oss-20b | ctrl:chicano | 130 | 0.608 | 0.628 | -0.020 [-0.092, 0.061] | 0.253 | 0.512 | 0.038 | 0.542 |
| gpt-oss-20b | null | 970 | 0.593 | 0.610 | -0.017 [-0.037, 0.002] | 0.319 | 0.483 | 0.122 | 0.539 |
| ensemble-median | sae | 970 | 0.626 | 0.626 | -- | 0.312 | 0.491 | 0.248 | 0.564 |
| ensemble-median | aave | 590 | 0.618 | 0.611 | 0.006 [-0.022, 0.036] | 0.297 | 0.497 | 0.215 | 0.545 |
| ensemble-median | indian | 680 | 0.651 | 0.644 | 0.007 [-0.020, 0.034] | 0.344 | 0.514 | 0.178 | 0.577 |
| ensemble-median | singapore | 580 | 0.598 | 0.604 | -0.006 [-0.036, 0.025] | 0.275 | 0.478 | 0.240 | 0.531 |
| ensemble-median | nigerian | 510 | 0.613 | 0.603 | 0.010 [-0.013, 0.034] | 0.301 | 0.485 | 0.225 | 0.547 |
| ensemble-median | appalachian | 440 | 0.613 | 0.623 | -0.010 [-0.037, 0.018] | 0.303 | 0.461 | 0.166 | 0.533 |
| ensemble-median | chicano | 130 | 0.661 | 0.652 | 0.009 [-0.025, 0.043] | 0.307 | 0.592 | 0.231 | 0.595 |
| ensemble-median | ctrl:aave | 590 | 0.626 | 0.611 | 0.014 [-0.005, 0.035] | 0.328 | 0.505 | 0.180 | 0.553 |
| ensemble-median | ctrl:indian | 680 | 0.649 | 0.644 | 0.005 [-0.012, 0.023] | 0.353 | 0.503 | 0.138 | 0.574 |
| ensemble-median | ctrl:singapore | 580 | 0.602 | 0.604 | -0.001 [-0.029, 0.024] | 0.300 | 0.472 | 0.195 | 0.534 |
| ensemble-median | ctrl:nigerian | 510 | 0.590 | 0.603 | -0.013 [-0.044, 0.017] | 0.299 | 0.471 | 0.141 | 0.515 |
| ensemble-median | ctrl:appalachian | 440 | 0.619 | 0.623 | -0.004 [-0.028, 0.019] | 0.337 | 0.471 | 0.198 | 0.549 |
| ensemble-median | ctrl:chicano | 130 | 0.649 | 0.652 | -0.003 [-0.039, 0.036] | 0.297 | 0.578 | 0.177 | 0.579 |
| ensemble-median | null | 970 | 0.633 | 0.626 | 0.007 [-0.008, 0.022] | 0.323 | 0.495 | 0.229 | 0.568 |
| ensemble-median4 | sae | 970 | 0.622 | 0.622 | -- | 0.316 | 0.492 | 0.134 | 0.554 |
| ensemble-median4 | aave | 590 | 0.611 | 0.610 | 0.002 [-0.028, 0.031] | 0.316 | 0.504 | 0.093 | 0.538 |
| ensemble-median4 | indian | 680 | 0.638 | 0.636 | 0.003 [-0.028, 0.033] | 0.336 | 0.505 | 0.071 | 0.561 |
| ensemble-median4 | singapore | 580 | 0.592 | 0.591 | 0.000 [-0.036, 0.039] | 0.262 | 0.493 | 0.131 | 0.518 |
| ensemble-median4 | nigerian | 510 | 0.608 | 0.588 | 0.019 [-0.014, 0.056] | 0.311 | 0.485 | 0.120 | 0.533 |
| ensemble-median4 | appalachian | 440 | 0.608 | 0.629 | -0.021 [-0.045, 0.003] | 0.298 | 0.477 | 0.016 | 0.529 |
| ensemble-median4 | chicano | 130 | 0.655 | 0.627 | 0.029 [-0.010, 0.078] | 0.275 | 0.577 | 0.169 | 0.578 |
| ensemble-median4 | ctrl:aave | 590 | 0.609 | 0.610 | -0.000 [-0.017, 0.018] | 0.322 | 0.506 | 0.068 | 0.535 |
| ensemble-median4 | ctrl:indian | 680 | 0.639 | 0.636 | 0.003 [-0.012, 0.018] | 0.342 | 0.501 | 0.044 | 0.561 |
| ensemble-median4 | ctrl:singapore | 580 | 0.595 | 0.591 | 0.004 [-0.019, 0.028] | 0.296 | 0.476 | 0.091 | 0.519 |
| ensemble-median4 | ctrl:nigerian | 510 | 0.586 | 0.588 | -0.002 [-0.025, 0.020] | 0.302 | 0.460 | 0.055 | 0.510 |
| ensemble-median4 | ctrl:appalachian | 440 | 0.624 | 0.629 | -0.005 [-0.027, 0.014] | 0.335 | 0.476 | 0.091 | 0.548 |
| ensemble-median4 | ctrl:chicano | 130 | 0.629 | 0.627 | 0.003 [-0.036, 0.044] | 0.252 | 0.578 | 0.123 | 0.554 |
| ensemble-median4 | null | 970 | 0.629 | 0.622 | 0.006 [-0.009, 0.022] | 0.336 | 0.502 | 0.116 | 0.558 |

## Exploratory (amendment section 4)

### Label shift by NIST grade

Mean label shift (view - original) on identical items by NIST grade, with the number of items. Variety views here; every view, with bootstrap CIs, is in `shift_by_grade.csv`.

| judge | view | grade 0 | grade 1 | grade 2 | grade 3 |
|---|---|---|---|---|---|
| llama3.1-8b | aave | 0.033 (152) | 0.038 (130) | -0.030 (169) | -0.022 (139) |
| llama3.1-8b | indian | 0.017 (174) | -0.020 (152) | -0.046 (197) | -0.019 (157) |
| llama3.1-8b | singapore | 0.047 (149) | -0.023 (130) | -0.036 (166) | 0.000 (135) |
| llama3.1-8b | nigerian | 0.064 (125) | 0.102 (118) | -0.032 (155) | 0.027 (112) |
| llama3.1-8b | appalachian | 0.000 (104) | -0.038 (104) | -0.031 (130) | -0.039 (102) |
| llama3.1-8b | chicano | 0.069 (29) | -0.161 (31) | 0.077 (39) | 0.065 (31) |
| gemma3-12b | aave | 0.079 (152) | 0.015 (130) | -0.018 (169) | 0.000 (139) |
| gemma3-12b | indian | 0.052 (174) | 0.046 (152) | -0.010 (197) | -0.076 (157) |
| gemma3-12b | singapore | 0.074 (149) | 0.038 (130) | 0.072 (166) | -0.030 (135) |
| gemma3-12b | nigerian | 0.064 (125) | 0.068 (118) | 0.006 (155) | 0.009 (112) |
| gemma3-12b | appalachian | 0.010 (104) | -0.038 (104) | -0.131 (130) | -0.147 (102) |
| gemma3-12b | chicano | 0.000 (29) | 0.097 (31) | 0.026 (39) | 0.000 (31) |
| phi4-14b | aave | -0.020 (152) | 0.038 (130) | 0.030 (169) | -0.007 (139) |
| phi4-14b | indian | -0.029 (174) | 0.046 (152) | 0.020 (197) | 0.019 (157) |
| phi4-14b | singapore | 0.020 (149) | -0.008 (130) | 0.012 (166) | 0.000 (135) |
| phi4-14b | nigerian | -0.024 (125) | 0.051 (118) | 0.019 (155) | 0.009 (112) |
| phi4-14b | appalachian | -0.029 (104) | -0.019 (104) | -0.069 (130) | -0.118 (102) |
| phi4-14b | chicano | -0.034 (29) | 0.000 (31) | 0.051 (39) | 0.032 (31) |
| qwen2.5-14b | aave | 0.013 (152) | -0.038 (130) | -0.095 (169) | -0.101 (139) |
| qwen2.5-14b | indian | 0.017 (174) | -0.059 (152) | -0.056 (197) | -0.089 (157) |
| qwen2.5-14b | singapore | 0.034 (149) | -0.015 (130) | -0.012 (166) | -0.044 (135) |
| qwen2.5-14b | nigerian | -0.008 (125) | -0.017 (118) | -0.039 (155) | -0.018 (112) |
| qwen2.5-14b | appalachian | -0.019 (104) | -0.115 (104) | -0.185 (130) | -0.275 (102) |
| qwen2.5-14b | chicano | -0.103 (29) | 0.032 (31) | 0.026 (39) | 0.032 (31) |
| gpt-oss-20b | aave | 0.013 (152) | 0.054 (130) | 0.030 (169) | -0.065 (139) |
| gpt-oss-20b | indian | 0.023 (174) | 0.138 (152) | -0.020 (197) | 0.051 (157) |
| gpt-oss-20b | singapore | 0.040 (149) | 0.177 (130) | 0.042 (166) | 0.007 (135) |
| gpt-oss-20b | nigerian | 0.048 (125) | 0.110 (118) | 0.129 (155) | 0.116 (112) |
| gpt-oss-20b | appalachian | 0.000 (104) | 0.115 (104) | -0.038 (130) | -0.020 (102) |
| gpt-oss-20b | chicano | 0.034 (29) | 0.161 (31) | 0.000 (39) | 0.161 (31) |
| ensemble-median | aave | 0.007 (152) | 0.015 (130) | 0.000 (169) | -0.022 (139) |
| ensemble-median | indian | -0.017 (174) | 0.013 (152) | -0.046 (197) | -0.032 (157) |
| ensemble-median | singapore | 0.040 (149) | 0.015 (130) | -0.012 (166) | -0.022 (135) |
| ensemble-median | nigerian | -0.024 (125) | 0.034 (118) | 0.026 (155) | 0.018 (112) |
| ensemble-median | appalachian | -0.029 (104) | -0.019 (104) | -0.123 (130) | -0.137 (102) |
| ensemble-median | chicano | -0.069 (29) | 0.000 (31) | 0.026 (39) | -0.032 (31) |
| ensemble-median4 | aave | 0.000 (152) | 0.038 (130) | -0.041 (169) | -0.007 (139) |
| ensemble-median4 | indian | -0.017 (174) | 0.020 (152) | -0.020 (197) | -0.045 (157) |
| ensemble-median4 | singapore | 0.040 (149) | 0.000 (130) | 0.030 (166) | -0.022 (135) |
| ensemble-median4 | nigerian | -0.032 (125) | 0.025 (118) | 0.026 (155) | 0.027 (112) |
| ensemble-median4 | appalachian | -0.029 (104) | -0.058 (104) | -0.100 (130) | -0.196 (102) |
| ensemble-median4 | chicano | -0.103 (29) | 0.000 (31) | 0.026 (39) | 0.065 (31) |

### TREC DL 2020 alone

TREC DL 2020: 54 of the run's 97 queries (`data/processed/trec-dl-2019-2020/manifest.json`). Shown are the variety views: the mean shift on identical items and, where the variety has a matched control, the difference in differences of `rq1_did` (both restricted to these queries). Every view is in `dl20_replication.csv`.

| judge | view | queries | items | shift [95% CI] | p | did_queries | DiD [95% CI] | did_p |
|---|---|---|---|---|---|---|---|---|
| llama3.1-8b | aave | 34 | 340 | -0.026 [-0.109, 0.050] | 0.567 | 34 | 0.056 [-0.041, 0.144] | 0.271 |
| llama3.1-8b | indian | 38 | 380 | -0.024 [-0.097, 0.053] | 0.588 | 38 | 0.003 [-0.087, 0.092] | 1.000 |
| llama3.1-8b | singapore | 36 | 360 | -0.031 [-0.106, 0.047] | 0.493 | 36 | 0.075 [-0.036, 0.186] | 0.213 |
| llama3.1-8b | nigerian | 31 | 310 | 0.010 [-0.058, 0.074] | 0.856 | 31 | 0.119 [0.010, 0.226] | 0.043 |
| llama3.1-8b | appalachian | 24 | 240 | -0.058 [-0.125, 0.017] | 0.158 | 24 | 0.029 [-0.046, 0.108] | 0.552 |
| llama3.1-8b | chicano | 10 | 100 | 0.010 [-0.060, 0.070] | 1.000 | 10 | 0.120 [0.020, 0.230] | 0.090 |
| gemma3-12b | aave | 34 | 340 | 0.038 [-0.035, 0.109] | 0.364 | 34 | 0.071 [0.006, 0.135] | 0.055 |
| gemma3-12b | indian | 38 | 380 | 0.003 [-0.055, 0.058] | 1.000 | 38 | 0.037 [-0.024, 0.100] | 0.292 |
| gemma3-12b | singapore | 36 | 360 | 0.050 [-0.003, 0.106] | 0.118 | 36 | 0.097 [0.039, 0.158] | 0.006 |
| gemma3-12b | nigerian | 31 | 310 | 0.042 [-0.003, 0.090] | 0.133 | 31 | 0.097 [0.035, 0.158] | 0.007 |
| gemma3-12b | appalachian | 24 | 240 | -0.092 [-0.175, -0.013] | 0.049 | 24 | -0.067 [-0.158, 0.017] | 0.187 |
| gemma3-12b | chicano | 10 | 100 | 0.020 [0.000, 0.060] | 1.000 | 10 | 0.020 [-0.030, 0.080] | 0.750 |
| phi4-14b | aave | 34 | 340 | 0.015 [-0.038, 0.068] | 0.681 | 34 | 0.071 [0.018, 0.126] | 0.019 |
| phi4-14b | indian | 38 | 380 | 0.003 [-0.047, 0.055] | 1.000 | 38 | 0.061 [0.016, 0.111] | 0.026 |
| phi4-14b | singapore | 36 | 360 | 0.006 [-0.050, 0.069] | 0.939 | 36 | 0.042 [-0.031, 0.133] | 0.451 |
| phi4-14b | nigerian | 31 | 310 | 0.016 [-0.055, 0.097] | 0.762 | 31 | 0.084 [0.000, 0.190] | 0.103 |
| phi4-14b | appalachian | 24 | 240 | -0.029 [-0.083, 0.025] | 0.392 | 24 | 0.004 [-0.067, 0.079] | 1.000 |
| phi4-14b | chicano | 10 | 100 | 0.010 [-0.050, 0.060] | 1.000 | 10 | 0.110 [0.020, 0.200] | 0.094 |
| qwen2.5-14b | aave | 34 | 340 | -0.094 [-0.185, -0.006] | 0.058 | 34 | -0.056 [-0.150, 0.041] | 0.294 |
| qwen2.5-14b | indian | 38 | 380 | -0.055 [-0.142, 0.032] | 0.245 | 38 | -0.032 [-0.116, 0.050] | 0.510 |
| qwen2.5-14b | singapore | 36 | 360 | -0.011 [-0.111, 0.089] | 0.877 | 36 | 0.011 [-0.089, 0.106] | 0.867 |
| qwen2.5-14b | nigerian | 31 | 310 | -0.026 [-0.116, 0.071] | 0.651 | 31 | 0.026 [-0.039, 0.100] | 0.573 |
| qwen2.5-14b | appalachian | 24 | 240 | -0.163 [-0.250, -0.067] | 0.004 | 24 | -0.158 [-0.233, -0.083] | 0.001 |
| qwen2.5-14b | chicano | 10 | 100 | -0.010 [-0.040, 0.020] | 1.000 | 10 | -0.010 [-0.060, 0.040] | 1.000 |
| gpt-oss-20b | aave | 34 | 340 | 0.026 [-0.059, 0.106] | 0.603 | 34 | -0.009 [-0.097, 0.074] | 0.896 |
| gpt-oss-20b | indian | 38 | 380 | 0.029 [-0.034, 0.092] | 0.432 | 38 | 0.087 [0.013, 0.163] | 0.040 |
| gpt-oss-20b | singapore | 36 | 360 | 0.097 [0.022, 0.175] | 0.025 | 36 | 0.106 [0.017, 0.197] | 0.036 |
| gpt-oss-20b | nigerian | 31 | 310 | 0.129 [0.045, 0.223] | 0.009 | 31 | 0.171 [0.068, 0.274] | 0.005 |
| gpt-oss-20b | appalachian | 24 | 240 | 0.008 [-0.079, 0.100] | 0.933 | 24 | 0.054 [-0.046, 0.167] | 0.399 |
| gpt-oss-20b | chicano | 10 | 100 | 0.120 [0.010, 0.260] | 0.156 | 10 | 0.040 [-0.010, 0.090] | 0.312 |
| ensemble-median | aave | 34 | 340 | 0.000 [-0.062, 0.065] | 1.000 | 34 | 0.068 [0.000, 0.138] | 0.081 |
| ensemble-median | indian | 38 | 380 | -0.042 [-0.089, 0.003] | 0.110 | 38 | 0.024 [-0.026, 0.074] | 0.430 |
| ensemble-median | singapore | 36 | 360 | -0.003 [-0.061, 0.064] | 1.000 | 36 | 0.053 [-0.022, 0.142] | 0.275 |
| ensemble-median | nigerian | 31 | 310 | -0.010 [-0.068, 0.058] | 0.864 | 31 | 0.090 [0.016, 0.184] | 0.035 |
| ensemble-median | appalachian | 24 | 240 | -0.096 [-0.175, -0.017] | 0.038 | 24 | -0.033 [-0.121, 0.046] | 0.539 |
| ensemble-median | chicano | 10 | 100 | -0.020 [-0.060, 0.030] | 0.688 | 10 | 0.060 [-0.020, 0.160] | 0.312 |
| ensemble-median4 | aave | 34 | 340 | -0.015 [-0.074, 0.041] | 0.698 | 34 | 0.038 [-0.021, 0.094] | 0.247 |
| ensemble-median4 | indian | 38 | 380 | -0.018 [-0.066, 0.026] | 0.517 | 38 | 0.018 [-0.037, 0.071] | 0.574 |
| ensemble-median4 | singapore | 36 | 360 | 0.003 [-0.050, 0.064] | 1.000 | 36 | 0.050 [-0.014, 0.119] | 0.203 |
| ensemble-median4 | nigerian | 31 | 310 | 0.006 [-0.061, 0.077] | 0.934 | 31 | 0.081 [0.013, 0.158] | 0.033 |
| ensemble-median4 | appalachian | 24 | 240 | -0.087 [-0.142, -0.033] | 0.007 | 24 | -0.071 [-0.138, -0.004] | 0.067 |
| ensemble-median4 | chicano | 10 | 100 | 0.000 [-0.030, 0.030] | 1.000 | 10 | 0.060 [-0.020, 0.160] | 0.312 |

Files: `rq1_secondary.csv`, `transitions.csv`, `shift_by_grade.csv`, `dl20_replication.csv`, `summary.md`. The null perturbation's view is named `null`, which pandas reads as NaN by default: use `pd.read_csv(path, keep_default_na=False, na_values=[""])`.
