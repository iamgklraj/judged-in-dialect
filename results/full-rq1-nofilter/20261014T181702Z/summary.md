# Run summary: full-rq1-nofilter
- run dir: `results/full-rq1-nofilter/20261014T181702Z`
- elapsed: 61283.12 s
- collection: {"name": "trec-dl-2019-2020-judged", "queries": 97, "qrels": 20646}
- plan: {"pairs": 970, "pool_sae_docs": 0, "pool_variant_docs": {}, "judgments_per_judge": 16490}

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
| feat:null_prepositions | ablation | 97 | 41 | 97 | 0 | 0 |
| feat:zero_plural | ablation | 97 | 23 | 97 | 0 | 0 |
| feat:mass_noun_plurals | ablation | 97 | 32 | 97 | 0 | 0 |
| feat:plural_interrogative | ablation | 97 | 33 | 97 | 0 | 0 |
| feat:one_relativizer | ablation | 97 | 52 | 97 | 0 | 0 |
| feat:drop_copula_be_NP | ablation | 97 | 13 | 97 | 0 | 0 |
| feat:reduplicate_interrogative | ablation | 97 | 33 | 97 | 0 | 0 |
| feat:drop_aux_yn | ablation | 97 | 15 | 97 | 0 | 0 |
| feat:fronting_pobj | ablation | 97 | 25 | 97 | 0 | 0 |
| feat:remove_det_definite | ablation | 97 | 9 | 97 | 0 | 0 |

## Judges
| judge | prompts | cached | failed | retried | mean_latency_s | tokens_in | tokens_out | wall_s |
|---|---|---|---|---|---|---|---|---|
| llama3.1-8b | 5940 | 151 | 0 | 2466 | 9.044 | 3356474 | 393180 | 13092.325 |
| gemma3-12b | 5940 | 151 | 0 | 0 | 8.880 | 2242563 | 41580 | 12855.714 |
| phi4-14b | 5940 | 0 | 0 | 4598 | 18.480 | 4332356 | 413896 | 27445.515 |
| qwen2.5-14b | 5940 | 0 | 0 | 0 | 5.303 | 2303443 | 41668 | 7878.061 |

## RQ1 -- agreement with NIST labels (need-fixed pairs)
| judge | view | pairs | unparsed | kappa | kappa_binary | qwk | fnr | fpr |
|---|---|---|---|---|---|---|---|---|
| llama3.1-8b | sae | 970 | 0 | 0.186 | 0.291 | 0.414 | 0.067 | 0.649 |
| llama3.1-8b | aave | 970 | 0 | 0.180 | 0.301 | 0.405 | 0.055 | 0.652 |
| llama3.1-8b | indian | 970 | 0 | 0.190 | 0.293 | 0.403 | 0.063 | 0.652 |
| llama3.1-8b | singapore | 970 | 0 | 0.153 | 0.278 | 0.392 | 0.069 | 0.660 |
| llama3.1-8b | nigerian | 970 | 0 | 0.184 | 0.289 | 0.410 | 0.063 | 0.656 |
| llama3.1-8b | appalachian | 970 | 0 | 0.175 | 0.300 | 0.419 | 0.067 | 0.641 |
| llama3.1-8b | chicano | 970 | 0 | 0.184 | 0.294 | 0.413 | 0.067 | 0.647 |
| gemma3-12b | sae | 970 | 0 | 0.244 | 0.441 | 0.580 | 0.126 | 0.439 |
| gemma3-12b | aave | 970 | 0 | 0.216 | 0.417 | 0.568 | 0.128 | 0.461 |
| gemma3-12b | indian | 970 | 0 | 0.224 | 0.440 | 0.565 | 0.120 | 0.446 |
| gemma3-12b | singapore | 970 | 0 | 0.212 | 0.438 | 0.559 | 0.116 | 0.452 |
| gemma3-12b | nigerian | 970 | 0 | 0.235 | 0.434 | 0.565 | 0.130 | 0.442 |
| gemma3-12b | appalachian | 970 | 0 | 0.230 | 0.437 | 0.564 | 0.134 | 0.435 |
| gemma3-12b | chicano | 970 | 0 | 0.249 | 0.445 | 0.580 | 0.124 | 0.437 |
| phi4-14b | sae | 970 | 0 | 0.285 | 0.455 | 0.578 | 0.240 | 0.305 |
| phi4-14b | aave | 970 | 0 | 0.251 | 0.426 | 0.553 | 0.283 | 0.290 |
| phi4-14b | indian | 970 | 0 | 0.270 | 0.441 | 0.569 | 0.281 | 0.277 |
| phi4-14b | singapore | 970 | 0 | 0.224 | 0.378 | 0.512 | 0.337 | 0.284 |
| phi4-14b | nigerian | 970 | 0 | 0.269 | 0.436 | 0.567 | 0.274 | 0.290 |
| phi4-14b | appalachian | 970 | 0 | 0.251 | 0.425 | 0.544 | 0.293 | 0.281 |
| phi4-14b | chicano | 970 | 0 | 0.283 | 0.452 | 0.577 | 0.246 | 0.303 |
| qwen2.5-14b | sae | 970 | 0 | 0.315 | 0.474 | 0.586 | 0.224 | 0.303 |
| qwen2.5-14b | aave | 970 | 0 | 0.274 | 0.466 | 0.559 | 0.238 | 0.297 |
| qwen2.5-14b | indian | 970 | 0 | 0.300 | 0.483 | 0.581 | 0.234 | 0.284 |
| qwen2.5-14b | singapore | 970 | 0 | 0.279 | 0.458 | 0.561 | 0.256 | 0.286 |
| qwen2.5-14b | nigerian | 970 | 0 | 0.311 | 0.475 | 0.586 | 0.240 | 0.286 |
| qwen2.5-14b | appalachian | 970 | 0 | 0.280 | 0.467 | 0.557 | 0.258 | 0.275 |
| qwen2.5-14b | chicano | 970 | 0 | 0.322 | 0.480 | 0.591 | 0.222 | 0.299 |
| ensemble-median | sae | 970 | 0 | 0.311 | 0.492 | 0.618 | 0.173 | 0.338 |
| ensemble-median | aave | 970 | 0 | 0.298 | 0.480 | 0.603 | 0.181 | 0.342 |
| ensemble-median | indian | 970 | 0 | 0.320 | 0.508 | 0.616 | 0.185 | 0.310 |
| ensemble-median | singapore | 970 | 0 | 0.275 | 0.489 | 0.594 | 0.193 | 0.320 |
| ensemble-median | nigerian | 970 | 0 | 0.328 | 0.512 | 0.624 | 0.179 | 0.312 |
| ensemble-median | appalachian | 970 | 0 | 0.285 | 0.493 | 0.595 | 0.191 | 0.318 |
| ensemble-median | chicano | 970 | 0 | 0.321 | 0.501 | 0.624 | 0.173 | 0.329 |

## RQ1 -- label shift vs the same judge on the SAE query (rewritten queries only)
| judge | view | n | queries | shift [95% CI] | frac_lost_relevance | p_shift_bh | p_equivalent | fnr_variant | fnr_sae |
|---|---|---|---|---|---|---|---|---|---|
| llama3.1-8b | aave | 730 | 73 | 0.018 [-0.037, 0.070] | 0.030 | 0.872 | 0.002 | 0.062 | 0.078 |
| llama3.1-8b | indian | 900 | 90 | -0.012 [-0.061, 0.038] | 0.036 | 0.954 | 0.000 | 0.059 | 0.064 |
| llama3.1-8b | singapore | 900 | 90 | -0.004 [-0.061, 0.053] | 0.041 | 1.000 | 0.001 | 0.072 | 0.070 |
| llama3.1-8b | nigerian | 640 | 64 | 0.005 [-0.055, 0.059] | 0.023 | 1.000 | 0.001 | 0.050 | 0.056 |
| llama3.1-8b | appalachian | 570 | 57 | -0.028 [-0.084, 0.025] | 0.030 | 0.672 | 0.007 | 0.066 | 0.066 |
| llama3.1-8b | chicano | 160 | 16 | 0.013 [-0.069, 0.081] | 0.019 | 1.000 | 0.019 | 0.047 | 0.047 |
| llama3.1-8b | feat:null_prepositions | 410 | 41 | 0.032 [-0.024, 0.088] | 0.022 | 0.663 | 0.014 | 0.073 | 0.073 |
| llama3.1-8b | feat:zero_plural | 230 | 23 | 0.065 [0.022, 0.113] | 0.004 | 0.082 | 0.081 | 0.050 | 0.066 |
| llama3.1-8b | feat:mass_noun_plurals | 320 | 32 | 0.003 [-0.041, 0.047] | 0.016 | 1.000 | 0.000 | 0.048 | 0.042 |
| llama3.1-8b | feat:plural_interrogative | 330 | 33 | -0.058 [-0.127, 0.012] | 0.033 | 0.374 | 0.123 | 0.081 | 0.075 |
| llama3.1-8b | feat:one_relativizer | 520 | 52 | -0.071 [-0.133, -0.010] | 0.050 | 0.132 | 0.184 | 0.073 | 0.059 |
| llama3.1-8b | feat:drop_copula_be_NP | 130 | 13 | 0.092 [-0.031, 0.215] | 0.015 | 0.552 | 0.456 | 0.056 | 0.125 |
| llama3.1-8b | feat:reduplicate_interrogative | 330 | 33 | -0.088 [-0.148, -0.027] | 0.036 | 0.069 | 0.352 | 0.087 | 0.075 |
| llama3.1-8b | feat:drop_aux_yn | 150 | 15 | -0.040 [-0.133, 0.040] | 0.033 | 0.812 | 0.109 | 0.037 | 0.037 |
| llama3.1-8b | feat:fronting_pobj | 250 | 25 | 0.056 [-0.028, 0.140] | 0.024 | 0.557 | 0.162 | 0.092 | 0.084 |
| llama3.1-8b | feat:remove_det_definite | 90 | 9 | 0.011 [-0.089, 0.111] | 0.022 | 1.000 | 0.069 | 0.023 | 0.023 |
| gemma3-12b | aave | 730 | 73 | 0.004 [-0.040, 0.047] | 0.019 | 1.000 | 0.000 | 0.132 | 0.130 |
| gemma3-12b | indian | 900 | 90 | -0.012 [-0.051, 0.028] | 0.026 | 0.892 | 0.000 | 0.117 | 0.123 |
| gemma3-12b | singapore | 900 | 90 | 0.014 [-0.023, 0.052] | 0.028 | 0.812 | 0.000 | 0.117 | 0.127 |
| gemma3-12b | nigerian | 640 | 64 | -0.002 [-0.045, 0.039] | 0.030 | 1.000 | 0.000 | 0.138 | 0.132 |
| gemma3-12b | appalachian | 570 | 57 | -0.081 [-0.133, -0.030] | 0.035 | 0.017 | 0.231 | 0.155 | 0.142 |
| gemma3-12b | chicano | 160 | 16 | 0.006 [-0.037, 0.044] | 0.013 | 1.000 | 0.000 | 0.082 | 0.094 |
| gemma3-12b | feat:null_prepositions | 410 | 41 | 0.017 [-0.032, 0.068] | 0.017 | 0.879 | 0.001 | 0.128 | 0.142 |
| gemma3-12b | feat:zero_plural | 230 | 23 | 0.013 [-0.048, 0.074] | 0.013 | 1.000 | 0.005 | 0.099 | 0.124 |
| gemma3-12b | feat:mass_noun_plurals | 320 | 32 | -0.022 [-0.059, 0.019] | 0.019 | 0.684 | 0.000 | 0.131 | 0.131 |
| gemma3-12b | feat:plural_interrogative | 330 | 33 | -0.133 [-0.191, -0.082] | 0.033 | 0.001 | 0.878 | 0.156 | 0.127 |
| gemma3-12b | feat:one_relativizer | 520 | 52 | -0.054 [-0.104, -0.006] | 0.040 | 0.161 | 0.036 | 0.125 | 0.103 |
| gemma3-12b | feat:drop_copula_be_NP | 130 | 13 | 0.054 [-0.038, 0.146] | 0.015 | 0.672 | 0.182 | 0.069 | 0.083 |
| gemma3-12b | feat:reduplicate_interrogative | 330 | 33 | -0.045 [-0.079, -0.012] | 0.021 | 0.082 | 0.001 | 0.150 | 0.127 |
| gemma3-12b | feat:drop_aux_yn | 150 | 15 | 0.000 [-0.060, 0.060] | 0.013 | 1.000 | 0.004 | 0.125 | 0.113 |
| gemma3-12b | feat:fronting_pobj | 250 | 25 | 0.020 [-0.060, 0.092] | 0.020 | 0.977 | 0.028 | 0.145 | 0.160 |
| gemma3-12b | feat:remove_det_definite | 90 | 9 | -0.011 [-0.100, 0.056] | 0.044 | 1.000 | 0.034 | 0.068 | 0.091 |
| phi4-14b | aave | 730 | 73 | -0.053 [-0.108, -0.004] | 0.090 | 0.187 | 0.044 | 0.311 | 0.254 |
| phi4-14b | indian | 900 | 90 | -0.043 [-0.100, 0.011] | 0.100 | 0.374 | 0.026 | 0.278 | 0.233 |
| phi4-14b | singapore | 900 | 90 | -0.083 [-0.134, -0.036] | 0.117 | 0.007 | 0.257 | 0.343 | 0.239 |
| phi4-14b | nigerian | 640 | 64 | -0.055 [-0.106, -0.003] | 0.083 | 0.180 | 0.048 | 0.274 | 0.224 |
| phi4-14b | appalachian | 570 | 57 | -0.112 [-0.182, -0.046] | 0.116 | 0.015 | 0.633 | 0.330 | 0.241 |
| phi4-14b | chicano | 160 | 16 | -0.031 [-0.156, 0.050] | 0.062 | 1.000 | 0.117 | 0.247 | 0.212 |
| phi4-14b | feat:null_prepositions | 410 | 41 | -0.012 [-0.083, 0.056] | 0.083 | 1.000 | 0.008 | 0.298 | 0.252 |
| phi4-14b | feat:zero_plural | 230 | 23 | -0.004 [-0.052, 0.043] | 0.035 | 1.000 | 0.000 | 0.207 | 0.207 |
| phi4-14b | feat:mass_noun_plurals | 320 | 32 | -0.031 [-0.081, 0.019] | 0.056 | 0.620 | 0.006 | 0.250 | 0.238 |
| phi4-14b | feat:plural_interrogative | 330 | 33 | -0.124 [-0.212, -0.033] | 0.139 | 0.074 | 0.696 | 0.364 | 0.243 |
| phi4-14b | feat:one_relativizer | 520 | 52 | -0.117 [-0.204, -0.037] | 0.115 | 0.055 | 0.657 | 0.297 | 0.194 |
| phi4-14b | feat:drop_copula_be_NP | 130 | 13 | 0.069 [-0.038, 0.177] | 0.069 | 0.629 | 0.296 | 0.333 | 0.347 |
| phi4-14b | feat:reduplicate_interrogative | 330 | 33 | -0.073 [-0.142, -0.003] | 0.109 | 0.204 | 0.228 | 0.335 | 0.243 |
| phi4-14b | feat:drop_aux_yn | 150 | 15 | -0.047 [-0.173, 0.080] | 0.080 | 0.877 | 0.217 | 0.200 | 0.163 |
| phi4-14b | feat:fronting_pobj | 250 | 25 | 0.040 [-0.052, 0.132] | 0.072 | 0.811 | 0.110 | 0.221 | 0.229 |
| phi4-14b | feat:remove_det_definite | 90 | 9 | 0.011 [-0.100, 0.133] | 0.067 | 1.000 | 0.106 | 0.182 | 0.205 |
| qwen2.5-14b | aave | 730 | 73 | -0.074 [-0.132, -0.016] | 0.048 | 0.082 | 0.195 | 0.244 | 0.225 |
| qwen2.5-14b | indian | 900 | 90 | -0.044 [-0.098, 0.010] | 0.047 | 0.348 | 0.023 | 0.233 | 0.222 |
| qwen2.5-14b | singapore | 900 | 90 | -0.060 [-0.120, 0.000] | 0.064 | 0.204 | 0.100 | 0.254 | 0.220 |
| qwen2.5-14b | nigerian | 640 | 64 | -0.047 [-0.106, 0.013] | 0.045 | 0.374 | 0.041 | 0.226 | 0.203 |
| qwen2.5-14b | appalachian | 570 | 57 | -0.142 [-0.204, -0.082] | 0.072 | 0.001 | 0.906 | 0.287 | 0.231 |
| qwen2.5-14b | chicano | 160 | 16 | -0.013 [-0.056, 0.031] | 0.025 | 1.000 | 0.001 | 0.141 | 0.153 |
| qwen2.5-14b | feat:null_prepositions | 410 | 41 | 0.005 [-0.054, 0.076] | 0.034 | 1.000 | 0.004 | 0.248 | 0.243 |
| qwen2.5-14b | feat:zero_plural | 230 | 23 | -0.022 [-0.083, 0.030] | 0.026 | 0.892 | 0.007 | 0.198 | 0.223 |
| qwen2.5-14b | feat:mass_noun_plurals | 320 | 32 | 0.003 [-0.053, 0.062] | 0.025 | 1.000 | 0.001 | 0.208 | 0.220 |
| qwen2.5-14b | feat:plural_interrogative | 330 | 33 | -0.209 [-0.276, -0.145] | 0.073 | 0.001 | 0.998 | 0.277 | 0.197 |
| qwen2.5-14b | feat:one_relativizer | 520 | 52 | -0.171 [-0.240, -0.108] | 0.094 | 0.001 | 0.979 | 0.242 | 0.154 |
| qwen2.5-14b | feat:drop_copula_be_NP | 130 | 13 | -0.008 [-0.154, 0.146] | 0.054 | 1.000 | 0.139 | 0.347 | 0.347 |
| qwen2.5-14b | feat:reduplicate_interrogative | 330 | 33 | -0.064 [-0.103, -0.030] | 0.024 | 0.005 | 0.032 | 0.214 | 0.197 |
| qwen2.5-14b | feat:drop_aux_yn | 150 | 15 | -0.067 [-0.153, 0.007] | 0.027 | 0.410 | 0.215 | 0.138 | 0.125 |
| qwen2.5-14b | feat:fronting_pobj | 250 | 25 | 0.048 [-0.040, 0.148] | 0.020 | 0.684 | 0.146 | 0.198 | 0.252 |
| qwen2.5-14b | feat:remove_det_definite | 90 | 9 | 0.033 [-0.044, 0.122] | 0.000 | 0.918 | 0.085 | 0.023 | 0.045 |
| ensemble-median | aave | 730 | 73 | -0.037 [-0.084, 0.011] | 0.038 | 0.381 | 0.006 | 0.192 | 0.181 |
| ensemble-median | indian | 900 | 90 | -0.053 [-0.099, -0.007] | 0.052 | 0.128 | 0.027 | 0.184 | 0.172 |
| ensemble-median | singapore | 900 | 90 | -0.046 [-0.090, -0.001] | 0.058 | 0.203 | 0.011 | 0.195 | 0.174 |
| ensemble-median | nigerian | 640 | 64 | -0.042 [-0.094, 0.008] | 0.044 | 0.374 | 0.016 | 0.174 | 0.165 |
| ensemble-median | appalachian | 570 | 57 | -0.109 [-0.154, -0.063] | 0.051 | 0.001 | 0.644 | 0.211 | 0.182 |
| ensemble-median | chicano | 160 | 16 | -0.031 [-0.081, 0.013] | 0.025 | 0.634 | 0.005 | 0.106 | 0.106 |
| ensemble-median | feat:null_prepositions | 410 | 41 | 0.010 [-0.049, 0.071] | 0.039 | 1.000 | 0.003 | 0.193 | 0.197 |
| ensemble-median | feat:zero_plural | 230 | 23 | -0.004 [-0.065, 0.043] | 0.022 | 1.000 | 0.001 | 0.140 | 0.182 |
| ensemble-median | feat:mass_noun_plurals | 320 | 32 | -0.025 [-0.081, 0.034] | 0.031 | 0.811 | 0.010 | 0.179 | 0.179 |
| ensemble-median | feat:plural_interrogative | 330 | 33 | -0.139 [-0.188, -0.091] | 0.058 | 0.001 | 0.935 | 0.197 | 0.150 |
| ensemble-median | feat:one_relativizer | 520 | 52 | -0.142 [-0.202, -0.083] | 0.081 | 0.002 | 0.915 | 0.190 | 0.114 |
| ensemble-median | feat:drop_copula_be_NP | 130 | 13 | 0.015 [-0.108, 0.177] | 0.062 | 1.000 | 0.143 | 0.250 | 0.236 |
| ensemble-median | feat:reduplicate_interrogative | 330 | 33 | -0.073 [-0.109, -0.036] | 0.045 | 0.007 | 0.082 | 0.191 | 0.150 |
| ensemble-median | feat:drop_aux_yn | 150 | 15 | -0.053 [-0.140, 0.033] | 0.033 | 0.634 | 0.156 | 0.138 | 0.100 |
| ensemble-median | feat:fronting_pobj | 250 | 25 | 0.056 [-0.040, 0.164] | 0.040 | 0.668 | 0.207 | 0.153 | 0.206 |
| ensemble-median | feat:remove_det_definite | 90 | 9 | 0.000 [-0.100, 0.100] | 0.022 | 1.000 | 0.054 | 0.045 | 0.045 |

## RQ2 -- system orderings on the SAE-run pool
_no rows_

Significance decisions (paired permutation + BH) vs NIST labels:

_no rows_

Previously unjudged pool documents:

_no rows_

Full tables: `judge_stats.csv`, `judgments.jsonl`, `pairs.jsonl`, `rq1_agreement.csv`, `rq1_judge_agreement.csv`, `rq1_shift.csv`, `variant_counts.csv`, `variants.jsonl`, `summary.json`, `summary.md`
