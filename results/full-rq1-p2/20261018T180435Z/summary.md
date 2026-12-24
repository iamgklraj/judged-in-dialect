# Run summary: full-rq1-p2
- run dir: `results/full-rq1-p2/20261018T180435Z`
- elapsed: 48567.28 s
- collection: {"name": "trec-dl-2019-2020-judged", "queries": 97, "qrels": 20646}
- plan: {"pairs": 970, "pool_sae_docs": 0, "pool_variant_docs": {}, "judgments_per_judge": 11650}

## Variants
| view | kind | queries | changed | kept | dropped_by_filter | missing |
|---|---|---|---|---|---|---|
| sae | reference | 97 | 0 | 97 | 0 | 0 |
| aave | variety | 97 | 73 | 97 | 0 | 0 |
| indian | variety | 97 | 90 | 97 | 0 | 0 |
| singapore | variety | 97 | 90 | 97 | 0 | 0 |
| nigerian | variety | 97 | 64 | 97 | 0 | 0 |
| appalachian | variety | 97 | 57 | 97 | 0 | 0 |
| chicano | variety | 97 | 16 | 97 | 0 | 0 |
| ctrl:aave | control | 97 | 73 | 73 | 0 | 24 |
| ctrl:indian | control | 97 | 90 | 90 | 0 | 7 |
| ctrl:singapore | control | 97 | 89 | 89 | 0 | 8 |
| ctrl:nigerian | control | 97 | 64 | 64 | 0 | 33 |
| ctrl:appalachian | control | 97 | 57 | 57 | 0 | 40 |
| ctrl:chicano | control | 97 | 16 | 16 | 0 | 81 |
| null | control | 97 | 97 | 97 | 0 | 0 |

## Judges
| judge | prompts | cached | failed | retried | mean_latency_s | tokens_in | tokens_out | wall_s |
|---|---|---|---|---|---|---|---|---|
| phi4-14b | 6830 | 0 | 0 | 32 | 12.717 | 1099009 | 325677 | 24234.378 |
| qwen2.5-14b | 6830 | 0 | 0 | 33 | 13.033 | 1242352 | 349085 | 24321.061 |

## RQ1 -- agreement with NIST labels (need-fixed pairs)
| judge | view | pairs | unparsed | kappa | kappa_binary | qwk | fnr | fpr |
|---|---|---|---|---|---|---|---|---|
| phi4-14b | sae | 970 | 0 | 0.289 | 0.470 | 0.610 | 0.110 | 0.426 |
| phi4-14b | aave | 970 | 0 | 0.254 | 0.442 | 0.568 | 0.106 | 0.459 |
| phi4-14b | indian | 970 | 0 | 0.266 | 0.449 | 0.573 | 0.118 | 0.439 |
| phi4-14b | singapore | 970 | 0 | 0.242 | 0.440 | 0.562 | 0.120 | 0.446 |
| phi4-14b | nigerian | 970 | 0 | 0.270 | 0.444 | 0.590 | 0.118 | 0.444 |
| phi4-14b | appalachian | 970 | 0 | 0.271 | 0.435 | 0.579 | 0.136 | 0.435 |
| phi4-14b | chicano | 970 | 0 | 0.286 | 0.468 | 0.608 | 0.110 | 0.429 |
| phi4-14b | ctrl:aave | 730 | 0 | 0.258 | 0.464 | 0.576 | 0.161 | 0.381 |
| phi4-14b | ctrl:indian | 900 | 0 | 0.266 | 0.485 | 0.596 | 0.146 | 0.374 |
| phi4-14b | ctrl:singapore | 890 | 0 | 0.248 | 0.465 | 0.576 | 0.144 | 0.396 |
| phi4-14b | ctrl:nigerian | 640 | 0 | 0.261 | 0.507 | 0.602 | 0.126 | 0.373 |
| phi4-14b | ctrl:appalachian | 570 | 0 | 0.247 | 0.482 | 0.606 | 0.132 | 0.393 |
| phi4-14b | ctrl:chicano | 160 | 0 | 0.234 | 0.525 | 0.593 | 0.047 | 0.440 |
| phi4-14b | null | 970 | 0 | 0.274 | 0.476 | 0.609 | 0.112 | 0.418 |
| qwen2.5-14b | sae | 970 | 0 | 0.318 | 0.509 | 0.589 | 0.295 | 0.193 |
| qwen2.5-14b | aave | 970 | 0 | 0.286 | 0.471 | 0.575 | 0.333 | 0.193 |
| qwen2.5-14b | indian | 970 | 0 | 0.292 | 0.481 | 0.574 | 0.319 | 0.197 |
| qwen2.5-14b | singapore | 970 | 0 | 0.282 | 0.476 | 0.572 | 0.307 | 0.214 |
| qwen2.5-14b | nigerian | 970 | 0 | 0.300 | 0.476 | 0.586 | 0.313 | 0.208 |
| qwen2.5-14b | appalachian | 970 | 0 | 0.295 | 0.469 | 0.561 | 0.341 | 0.186 |
| qwen2.5-14b | chicano | 970 | 0 | 0.319 | 0.513 | 0.589 | 0.289 | 0.195 |
| qwen2.5-14b | ctrl:aave | 730 | 0 | 0.303 | 0.500 | 0.588 | 0.329 | 0.166 |
| qwen2.5-14b | ctrl:indian | 900 | 0 | 0.306 | 0.512 | 0.597 | 0.326 | 0.157 |
| qwen2.5-14b | ctrl:singapore | 890 | 0 | 0.277 | 0.484 | 0.565 | 0.330 | 0.182 |
| qwen2.5-14b | ctrl:nigerian | 640 | 0 | 0.310 | 0.500 | 0.576 | 0.312 | 0.183 |
| qwen2.5-14b | ctrl:appalachian | 570 | 0 | 0.296 | 0.467 | 0.591 | 0.340 | 0.187 |
| qwen2.5-14b | ctrl:chicano | 160 | 0 | 0.285 | 0.550 | 0.618 | 0.235 | 0.213 |
| qwen2.5-14b | null | 970 | 0 | 0.309 | 0.508 | 0.591 | 0.309 | 0.180 |

## RQ1 -- label shift vs the same judge on the SAE query (rewritten queries only)
| judge | view | n | queries | shift [95% CI] | frac_lost_relevance | p_shift_bh | p_equivalent | fnr_variant | fnr_sae |
|---|---|---|---|---|---|---|---|---|---|
| phi4-14b | aave | 730 | 73 | -0.036 [-0.078, 0.010] | 0.018 | 0.272 | 0.003 | 0.122 | 0.127 |
| phi4-14b | indian | 900 | 90 | -0.046 [-0.083, -0.008] | 0.029 | 0.059 | 0.003 | 0.117 | 0.108 |
| phi4-14b | singapore | 900 | 90 | -0.056 [-0.094, -0.014] | 0.029 | 0.035 | 0.016 | 0.127 | 0.117 |
| phi4-14b | nigerian | 640 | 64 | -0.028 [-0.080, 0.019] | 0.025 | 0.486 | 0.003 | 0.132 | 0.121 |
| phi4-14b | appalachian | 570 | 57 | -0.102 [-0.154, -0.058] | 0.030 | 0.001 | 0.528 | 0.145 | 0.102 |
| phi4-14b | chicano | 160 | 16 | 0.000 [-0.025, 0.025] | 0.000 | 1.000 | 0.000 | 0.059 | 0.059 |
| phi4-14b | ctrl:aave | 730 | 73 | -0.068 [-0.126, -0.018] | 0.040 | 0.066 | 0.131 | 0.161 | 0.127 |
| phi4-14b | ctrl:indian | 900 | 90 | -0.083 [-0.142, -0.032] | 0.056 | 0.022 | 0.278 | 0.146 | 0.108 |
| phi4-14b | ctrl:singapore | 890 | 89 | -0.060 [-0.111, -0.011] | 0.047 | 0.069 | 0.058 | 0.144 | 0.118 |
| phi4-14b | ctrl:nigerian | 640 | 64 | -0.048 [-0.094, -0.002] | 0.033 | 0.116 | 0.017 | 0.126 | 0.121 |
| phi4-14b | ctrl:appalachian | 570 | 57 | -0.072 [-0.118, -0.030] | 0.039 | 0.022 | 0.110 | 0.132 | 0.102 |
| phi4-14b | ctrl:chicano | 160 | 16 | -0.025 [-0.100, 0.050] | 0.019 | 0.687 | 0.038 | 0.047 | 0.059 |
| phi4-14b | null | 970 | 97 | -0.001 [-0.019, 0.018] | 0.014 | 1.000 | 0.000 | 0.112 | 0.110 |
| qwen2.5-14b | aave | 730 | 73 | -0.067 [-0.123, -0.012] | 0.067 | 0.059 | 0.127 | 0.350 | 0.301 |
| qwen2.5-14b | indian | 900 | 90 | -0.033 [-0.086, 0.018] | 0.052 | 0.417 | 0.008 | 0.324 | 0.299 |
| qwen2.5-14b | singapore | 900 | 90 | -0.011 [-0.066, 0.042] | 0.048 | 0.877 | 0.001 | 0.307 | 0.294 |
| qwen2.5-14b | nigerian | 640 | 64 | -0.003 [-0.059, 0.055] | 0.042 | 1.000 | 0.001 | 0.315 | 0.288 |
| qwen2.5-14b | appalachian | 570 | 57 | -0.133 [-0.193, -0.074] | 0.084 | 0.001 | 0.856 | 0.393 | 0.317 |
| qwen2.5-14b | chicano | 160 | 16 | 0.019 [-0.025, 0.062] | 0.006 | 0.791 | 0.001 | 0.224 | 0.259 |
| qwen2.5-14b | ctrl:aave | 730 | 73 | -0.049 [-0.101, -0.001] | 0.042 | 0.116 | 0.030 | 0.329 | 0.301 |
| qwen2.5-14b | ctrl:indian | 900 | 90 | -0.056 [-0.109, -0.011] | 0.052 | 0.092 | 0.045 | 0.326 | 0.299 |
| qwen2.5-14b | ctrl:singapore | 890 | 89 | -0.045 [-0.091, 0.000] | 0.045 | 0.116 | 0.011 | 0.330 | 0.298 |
| qwen2.5-14b | ctrl:nigerian | 640 | 64 | -0.039 [-0.080, -0.002] | 0.034 | 0.116 | 0.002 | 0.312 | 0.288 |
| qwen2.5-14b | ctrl:appalachian | 570 | 57 | -0.035 [-0.079, 0.004] | 0.040 | 0.162 | 0.002 | 0.340 | 0.317 |
| qwen2.5-14b | ctrl:chicano | 160 | 16 | 0.019 [-0.025, 0.056] | 0.025 | 0.650 | 0.001 | 0.235 | 0.259 |
| qwen2.5-14b | null | 970 | 97 | -0.013 [-0.030, 0.002] | 0.020 | 0.163 | 0.000 | 0.309 | 0.295 |

## RQ1 -- label shift beyond plain rewording (variety vs matched standard-English control)
| judge | variety | family | queries | items | DiD [95% CI] | p | p_bh | p_tost | 90% CI | mde | equivalent |
|---|---|---|---|---|---|---|---|---|---|---|---|
| phi4-14b | aave | confirmatory | 73 | 730 | 0.033 [-0.021, 0.089] | 0.275 | 0.541 | 0.010 | [-0.014, 0.080] | 0.079 | True |
| phi4-14b | indian | confirmatory | 90 | 900 | 0.038 [-0.021, 0.102] | 0.251 | 0.541 | 0.026 | [-0.015, 0.090] | 0.088 | True |
| phi4-14b | singapore | confirmatory | 89 | 890 | 0.007 [-0.047, 0.061] | 0.840 | 0.840 | 0.001 | [-0.040, 0.053] | 0.078 | True |
| phi4-14b | nigerian | confirmatory | 64 | 640 | 0.020 [-0.037, 0.080] | 0.539 | 0.651 | 0.005 | [-0.030, 0.071] | 0.085 | True |
| phi4-14b | appalachian | confirmatory | 57 | 570 | -0.030 [-0.084, 0.025] | 0.325 | 0.541 | 0.008 | [-0.077, 0.017] | 0.079 | True |
| phi4-14b | chicano | descriptive | 16 | 160 | 0.025 [-0.050, 0.106] | 0.664 | nan | 0.045 | [-0.047, 0.097] | 0.116 | False |
| qwen2.5-14b | aave | confirmatory | 73 | 730 | -0.018 [-0.075, 0.041] | 0.586 | 0.651 | 0.004 | [-0.068, 0.032] | 0.084 | True |
| qwen2.5-14b | indian | confirmatory | 90 | 900 | 0.022 [-0.046, 0.093] | 0.564 | 0.651 | 0.017 | [-0.038, 0.082] | 0.101 | False |
| qwen2.5-14b | singapore | confirmatory | 89 | 890 | 0.042 [-0.016, 0.101] | 0.188 | 0.541 | 0.028 | [-0.009, 0.092] | 0.084 | True |
| qwen2.5-14b | nigerian | confirmatory | 64 | 640 | 0.036 [-0.022, 0.095] | 0.264 | 0.541 | 0.020 | [-0.015, 0.087] | 0.085 | True |
| qwen2.5-14b | appalachian | confirmatory | 57 | 570 | -0.098 [-0.160, -0.035] | 0.004 | 0.041 | 0.479 | [-0.153, -0.044] | 0.091 | False |
| qwen2.5-14b | chicano | descriptive | 16 | 160 | 0.000 [-0.069, 0.062] | 1.000 | nan | 0.004 | [-0.058, 0.058] | 0.092 | True |

## RQ1 -- null perturbation (noise floor)
| judge | queries | items | mean_delta | ci_lo | ci_hi | churn | churn_ci_lo | churn_ci_hi |
|---|---|---|---|---|---|---|---|---|
| phi4-14b | 97 | 970 | -0.001 | -0.019 | 0.018 | 0.061 | 0.044 | 0.079 |
| qwen2.5-14b | 97 | 970 | -0.013 | -0.030 | 0.002 | 0.052 | 0.037 | 0.067 |

## RQ2 -- system orderings on the SAE-run pool
_no rows_

Significance decisions (paired permutation + BH) vs NIST labels:

_no rows_

Previously unjudged pool documents:

_no rows_

Full tables: `judge_stats.csv`, `judgments.jsonl`, `pairs.jsonl`, `parse_paths.csv`, `rq1_agreement.csv`, `rq1_did.csv`, `rq1_did_bounds.csv`, `rq1_judge_agreement.csv`, `rq1_null.csv`, `rq1_shift.csv`, `variant_counts.csv`, `variants.jsonl`, `summary.json`, `summary.md`
