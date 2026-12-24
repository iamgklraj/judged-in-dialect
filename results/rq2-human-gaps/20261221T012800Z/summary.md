# RQ2 gaps and RQ3's gap target on the human-validated rewrites

Analysis plan amendment 1, section 2: "Gaps. All five label conditions, on human-validated rewrites, with query-bootstrap CIs." Implementation note: docs/amendment-1-rq2-implementation-notes-2026-10-21.md.

- source run: `results/full-rq2-a3/20261021T075133Z` (full-rq2-a3); judges: qwen2.5-14b, phi4-14b
- human labels: `data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv`: 778 labels, 674 same need, 0 ignored as stale
- analysed: per variety, the rewrites that changed the query, that the author labelled same need, and that the run judged (its filter kept them)
- statistics: the run's settings (10,000 bootstrap resamples, 10,000 permutations, seed 0); BH within judge x condition
- the unrestricted recomputation reproduces the run's rq2_gaps.csv: yes: every row of the run's rq2_gaps.csv is reproduced

## Queries per variety

| view | queries | rewritten | same_need | changed_need | unsure | unlabelled | stale_ignored | validated_not_judged | analysed |
|---|---|---|---|---|---|---|---|---|---|
| aave | 97 | 73 | 71 | 2 | 0 | 0 | 0 | 1 | 70 |
| indian | 97 | 90 | 87 | 3 | 0 | 0 | 0 | 2 | 85 |
| singapore | 97 | 90 | 73 | 16 | 1 | 0 | 0 | 0 | 73 |
| nigerian | 97 | 64 | 58 | 6 | 0 | 0 | 0 | 1 | 57 |
| appalachian | 97 | 57 | 52 | 5 | 0 | 0 | 0 | 0 | 52 |
| chicano | 97 | 16 | 15 | 1 | 0 | 0 | 0 | 0 | 15 |

## Measured gap in nDCG@10, mean over systems

Per system, with CIs and BH-adjusted p, in `rq2_gaps.csv`.

| view | judge | condition | queries | gap |
|---|---|---|---|---|
| aave | nist | qrels | 70 | 0.011 |
| aave | nist | qrels_condensed | 70 | 0.003 |
| aave | qwen2.5-14b | judge_naive | 70 | 0.054 |
| aave | qwen2.5-14b | judge_sae_need | 70 | 0.009 |
| aave | qwen2.5-14b | hybrid_naive | 70 | 0.001 |
| aave | qwen2.5-14b | hybrid_sae_need | 70 | 0.001 |
| aave | phi4-14b | judge_naive | 70 | 0.009 |
| aave | phi4-14b | judge_sae_need | 70 | 0.006 |
| aave | phi4-14b | hybrid_naive | 70 | 0.001 |
| aave | phi4-14b | hybrid_sae_need | 70 | 0.001 |
| indian | nist | qrels | 85 | 0.018 |
| indian | nist | qrels_condensed | 85 | 0.010 |
| indian | qwen2.5-14b | judge_naive | 85 | 0.032 |
| indian | qwen2.5-14b | judge_sae_need | 85 | 0.016 |
| indian | qwen2.5-14b | hybrid_naive | 85 | 0.012 |
| indian | qwen2.5-14b | hybrid_sae_need | 85 | 0.013 |
| indian | phi4-14b | judge_naive | 85 | 0.007 |
| indian | phi4-14b | judge_sae_need | 85 | 0.016 |
| indian | phi4-14b | hybrid_naive | 85 | 0.011 |
| indian | phi4-14b | hybrid_sae_need | 85 | 0.012 |
| singapore | nist | qrels | 73 | 0.014 |
| singapore | nist | qrels_condensed | 73 | 0.009 |
| singapore | qwen2.5-14b | judge_naive | 73 | 0.023 |
| singapore | qwen2.5-14b | judge_sae_need | 73 | 0.009 |
| singapore | qwen2.5-14b | hybrid_naive | 73 | 0.007 |
| singapore | qwen2.5-14b | hybrid_sae_need | 73 | 0.009 |
| singapore | phi4-14b | judge_naive | 73 | 0.010 |
| singapore | phi4-14b | judge_sae_need | 73 | 0.010 |
| singapore | phi4-14b | hybrid_naive | 73 | 0.008 |
| singapore | phi4-14b | hybrid_sae_need | 73 | 0.009 |
| nigerian | nist | qrels | 57 | 0.004 |
| nigerian | nist | qrels_condensed | 57 | 0.003 |
| nigerian | qwen2.5-14b | judge_naive | 57 | 0.001 |
| nigerian | qwen2.5-14b | judge_sae_need | 57 | 0.006 |
| nigerian | qwen2.5-14b | hybrid_naive | 57 | 0.002 |
| nigerian | qwen2.5-14b | hybrid_sae_need | 57 | 0.003 |
| nigerian | phi4-14b | judge_naive | 57 | -0.000 |
| nigerian | phi4-14b | judge_sae_need | 57 | 0.003 |
| nigerian | phi4-14b | hybrid_naive | 57 | 0.002 |
| nigerian | phi4-14b | hybrid_sae_need | 57 | 0.003 |
| appalachian | nist | qrels | 52 | 0.017 |
| appalachian | nist | qrels_condensed | 52 | 0.012 |
| appalachian | qwen2.5-14b | judge_naive | 52 | 0.086 |
| appalachian | qwen2.5-14b | judge_sae_need | 52 | 0.012 |
| appalachian | qwen2.5-14b | hybrid_naive | 52 | 0.013 |
| appalachian | qwen2.5-14b | hybrid_sae_need | 52 | 0.012 |
| appalachian | phi4-14b | judge_naive | 52 | 0.029 |
| appalachian | phi4-14b | judge_sae_need | 52 | 0.013 |
| appalachian | phi4-14b | hybrid_naive | 52 | 0.013 |
| appalachian | phi4-14b | hybrid_sae_need | 52 | 0.013 |
| chicano | nist | qrels | 15 | -0.004 |
| chicano | nist | qrels_condensed | 15 | -0.009 |
| chicano | qwen2.5-14b | judge_naive | 15 | -0.005 |
| chicano | qwen2.5-14b | judge_sae_need | 15 | 0.001 |
| chicano | qwen2.5-14b | hybrid_naive | 15 | -0.014 |
| chicano | qwen2.5-14b | hybrid_sae_need | 15 | -0.008 |
| chicano | phi4-14b | judge_naive | 15 | -0.009 |
| chicano | phi4-14b | judge_sae_need | 15 | 0.001 |
| chicano | phi4-14b | hybrid_naive | 15 | -0.007 |
| chicano | phi4-14b | hybrid_sae_need | 15 | -0.006 |

## RQ3: prediction-powered estimate of the gap

| judge | view | condition | n_labeled | method | coverage | nominal | width | mean_abs_bias |
|---|---|---|---|---|---|---|---|---|
| phi4-14b | aave | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.034 | 0.003 |
| phi4-14b | aave | hybrid_naive | 5 | classical | 0.864 | 0.900 | 0.089 | 0.001 |
| phi4-14b | aave | hybrid_naive | 5 | ppi | 0.990 | 0.900 | 0.062 | 0.001 |
| phi4-14b | aave | hybrid_naive | 5 | ppi++ | 0.871 | 0.900 | 0.050 | 0.003 |
| phi4-14b | aave | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.034 | 0.003 |
| phi4-14b | aave | hybrid_naive | 10 | classical | 0.901 | 0.900 | 0.069 | 0.001 |
| phi4-14b | aave | hybrid_naive | 10 | ppi | 0.981 | 0.900 | 0.057 | 0.001 |
| phi4-14b | aave | hybrid_naive | 10 | ppi++ | 0.918 | 0.900 | 0.043 | 0.003 |
| phi4-14b | aave | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.034 | 0.003 |
| phi4-14b | aave | hybrid_naive | 20 | classical | 0.925 | 0.900 | 0.052 | 0.001 |
| phi4-14b | aave | hybrid_naive | 20 | ppi | 0.969 | 0.900 | 0.054 | 0.000 |
| phi4-14b | aave | hybrid_naive | 20 | ppi++ | 0.947 | 0.900 | 0.037 | 0.002 |
| phi4-14b | aave | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.034 | 0.003 |
| phi4-14b | aave | hybrid_sae_need | 5 | classical | 0.864 | 0.900 | 0.089 | 0.001 |
| phi4-14b | aave | hybrid_sae_need | 5 | ppi | 0.987 | 0.900 | 0.061 | 0.001 |
| phi4-14b | aave | hybrid_sae_need | 5 | ppi++ | 0.872 | 0.900 | 0.049 | 0.003 |
| phi4-14b | aave | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.034 | 0.003 |
| phi4-14b | aave | hybrid_sae_need | 10 | classical | 0.901 | 0.900 | 0.069 | 0.001 |
| phi4-14b | aave | hybrid_sae_need | 10 | ppi | 0.981 | 0.900 | 0.056 | 0.001 |
| phi4-14b | aave | hybrid_sae_need | 10 | ppi++ | 0.920 | 0.900 | 0.043 | 0.003 |
| phi4-14b | aave | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.034 | 0.003 |
| phi4-14b | aave | hybrid_sae_need | 20 | classical | 0.925 | 0.900 | 0.052 | 0.001 |
| phi4-14b | aave | hybrid_sae_need | 20 | ppi | 0.967 | 0.900 | 0.053 | 0.000 |
| phi4-14b | aave | hybrid_sae_need | 20 | ppi++ | 0.949 | 0.900 | 0.036 | 0.002 |
| phi4-14b | aave | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.044 | 0.006 |
| phi4-14b | aave | judge_naive | 5 | classical | 0.864 | 0.900 | 0.089 | 0.001 |
| phi4-14b | aave | judge_naive | 5 | ppi | 0.875 | 0.900 | 0.148 | 0.002 |
| phi4-14b | aave | judge_naive | 5 | ppi++ | 0.824 | 0.900 | 0.078 | 0.005 |
| phi4-14b | aave | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.044 | 0.006 |
| phi4-14b | aave | judge_naive | 10 | classical | 0.901 | 0.900 | 0.069 | 0.001 |
| phi4-14b | aave | judge_naive | 10 | ppi | 0.902 | 0.900 | 0.116 | 0.002 |
| phi4-14b | aave | judge_naive | 10 | ppi++ | 0.881 | 0.900 | 0.063 | 0.003 |
| phi4-14b | aave | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.044 | 0.006 |
| phi4-14b | aave | judge_naive | 20 | classical | 0.925 | 0.900 | 0.052 | 0.001 |
| phi4-14b | aave | judge_naive | 20 | ppi | 0.919 | 0.900 | 0.093 | 0.001 |
| phi4-14b | aave | judge_naive | 20 | ppi++ | 0.913 | 0.900 | 0.047 | 0.002 |
| phi4-14b | aave | judge_sae_need | 5 | prediction_only | 0.875 | 0.900 | 0.027 | 0.005 |
| phi4-14b | aave | judge_sae_need | 5 | classical | 0.864 | 0.900 | 0.089 | 0.001 |
| phi4-14b | aave | judge_sae_need | 5 | ppi | 0.887 | 0.900 | 0.084 | 0.001 |
| phi4-14b | aave | judge_sae_need | 5 | ppi++ | 0.827 | 0.900 | 0.067 | 0.003 |
| phi4-14b | aave | judge_sae_need | 10 | prediction_only | 0.875 | 0.900 | 0.027 | 0.005 |
| phi4-14b | aave | judge_sae_need | 10 | classical | 0.901 | 0.900 | 0.069 | 0.001 |
| phi4-14b | aave | judge_sae_need | 10 | ppi | 0.917 | 0.900 | 0.067 | 0.001 |
| phi4-14b | aave | judge_sae_need | 10 | ppi++ | 0.879 | 0.900 | 0.055 | 0.003 |
| phi4-14b | aave | judge_sae_need | 20 | prediction_only | 0.875 | 0.900 | 0.027 | 0.005 |
| phi4-14b | aave | judge_sae_need | 20 | classical | 0.925 | 0.900 | 0.052 | 0.001 |
| phi4-14b | aave | judge_sae_need | 20 | ppi | 0.942 | 0.900 | 0.055 | 0.001 |
| phi4-14b | aave | judge_sae_need | 20 | ppi++ | 0.921 | 0.900 | 0.043 | 0.002 |
| qwen2.5-14b | aave | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.033 | 0.002 |
| qwen2.5-14b | aave | hybrid_naive | 5 | classical | 0.864 | 0.900 | 0.089 | 0.001 |
| qwen2.5-14b | aave | hybrid_naive | 5 | ppi | 0.988 | 0.900 | 0.059 | 0.001 |
| qwen2.5-14b | aave | hybrid_naive | 5 | ppi++ | 0.875 | 0.900 | 0.049 | 0.003 |
| qwen2.5-14b | aave | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.033 | 0.002 |
| qwen2.5-14b | aave | hybrid_naive | 10 | classical | 0.901 | 0.900 | 0.069 | 0.001 |
| qwen2.5-14b | aave | hybrid_naive | 10 | ppi | 0.981 | 0.900 | 0.055 | 0.001 |
| qwen2.5-14b | aave | hybrid_naive | 10 | ppi++ | 0.921 | 0.900 | 0.043 | 0.003 |
| qwen2.5-14b | aave | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.033 | 0.002 |
| qwen2.5-14b | aave | hybrid_naive | 20 | classical | 0.925 | 0.900 | 0.052 | 0.001 |
| qwen2.5-14b | aave | hybrid_naive | 20 | ppi | 0.966 | 0.900 | 0.052 | 0.000 |
| qwen2.5-14b | aave | hybrid_naive | 20 | ppi++ | 0.946 | 0.900 | 0.036 | 0.002 |
| qwen2.5-14b | aave | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.034 | 0.003 |
| qwen2.5-14b | aave | hybrid_sae_need | 5 | classical | 0.864 | 0.900 | 0.089 | 0.001 |
| qwen2.5-14b | aave | hybrid_sae_need | 5 | ppi | 0.987 | 0.900 | 0.062 | 0.001 |
| qwen2.5-14b | aave | hybrid_sae_need | 5 | ppi++ | 0.873 | 0.900 | 0.051 | 0.003 |
| qwen2.5-14b | aave | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.034 | 0.003 |
| qwen2.5-14b | aave | hybrid_sae_need | 10 | classical | 0.901 | 0.900 | 0.069 | 0.001 |
| qwen2.5-14b | aave | hybrid_sae_need | 10 | ppi | 0.978 | 0.900 | 0.057 | 0.001 |
| qwen2.5-14b | aave | hybrid_sae_need | 10 | ppi++ | 0.920 | 0.900 | 0.044 | 0.003 |
| qwen2.5-14b | aave | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.034 | 0.003 |
| qwen2.5-14b | aave | hybrid_sae_need | 20 | classical | 0.925 | 0.900 | 0.052 | 0.001 |
| qwen2.5-14b | aave | hybrid_sae_need | 20 | ppi | 0.965 | 0.900 | 0.054 | 0.001 |
| qwen2.5-14b | aave | hybrid_sae_need | 20 | ppi++ | 0.946 | 0.900 | 0.037 | 0.002 |
| qwen2.5-14b | aave | judge_naive | 5 | prediction_only | 0.000 | 0.900 | 0.063 | 0.050 |
| qwen2.5-14b | aave | judge_naive | 5 | classical | 0.864 | 0.900 | 0.089 | 0.001 |
| qwen2.5-14b | aave | judge_naive | 5 | ppi | 0.850 | 0.900 | 0.210 | 0.002 |
| qwen2.5-14b | aave | judge_naive | 5 | ppi++ | 0.814 | 0.900 | 0.084 | 0.004 |
| qwen2.5-14b | aave | judge_naive | 10 | prediction_only | 0.000 | 0.900 | 0.063 | 0.050 |
| qwen2.5-14b | aave | judge_naive | 10 | classical | 0.901 | 0.900 | 0.069 | 0.001 |
| qwen2.5-14b | aave | judge_naive | 10 | ppi | 0.894 | 0.900 | 0.164 | 0.002 |
| qwen2.5-14b | aave | judge_naive | 10 | ppi++ | 0.874 | 0.900 | 0.064 | 0.002 |
| qwen2.5-14b | aave | judge_naive | 20 | prediction_only | 0.000 | 0.900 | 0.063 | 0.050 |
| qwen2.5-14b | aave | judge_naive | 20 | classical | 0.925 | 0.900 | 0.052 | 0.001 |
| qwen2.5-14b | aave | judge_naive | 20 | ppi | 0.905 | 0.900 | 0.132 | 0.002 |
| qwen2.5-14b | aave | judge_naive | 20 | ppi++ | 0.917 | 0.900 | 0.048 | 0.001 |
| qwen2.5-14b | aave | judge_sae_need | 5 | prediction_only | 0.875 | 0.900 | 0.028 | 0.008 |
| qwen2.5-14b | aave | judge_sae_need | 5 | classical | 0.864 | 0.900 | 0.089 | 0.001 |
| qwen2.5-14b | aave | judge_sae_need | 5 | ppi | 0.854 | 0.900 | 0.092 | 0.001 |
| qwen2.5-14b | aave | judge_sae_need | 5 | ppi++ | 0.822 | 0.900 | 0.068 | 0.002 |
| qwen2.5-14b | aave | judge_sae_need | 10 | prediction_only | 0.875 | 0.900 | 0.028 | 0.008 |
| qwen2.5-14b | aave | judge_sae_need | 10 | classical | 0.901 | 0.900 | 0.069 | 0.001 |
| qwen2.5-14b | aave | judge_sae_need | 10 | ppi | 0.891 | 0.900 | 0.073 | 0.001 |
| qwen2.5-14b | aave | judge_sae_need | 10 | ppi++ | 0.868 | 0.900 | 0.056 | 0.002 |
| qwen2.5-14b | aave | judge_sae_need | 20 | prediction_only | 0.875 | 0.900 | 0.028 | 0.008 |
| qwen2.5-14b | aave | judge_sae_need | 20 | classical | 0.925 | 0.900 | 0.052 | 0.001 |
| qwen2.5-14b | aave | judge_sae_need | 20 | ppi | 0.930 | 0.900 | 0.059 | 0.001 |
| qwen2.5-14b | aave | judge_sae_need | 20 | ppi++ | 0.919 | 0.900 | 0.044 | 0.002 |
| phi4-14b | appalachian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| phi4-14b | appalachian | hybrid_naive | 5 | classical | 0.804 | 0.900 | 0.073 | 0.001 |
| phi4-14b | appalachian | hybrid_naive | 5 | ppi | 0.984 | 0.900 | 0.047 | 0.000 |
| phi4-14b | appalachian | hybrid_naive | 5 | ppi++ | 0.824 | 0.900 | 0.038 | 0.004 |
| phi4-14b | appalachian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| phi4-14b | appalachian | hybrid_naive | 10 | classical | 0.880 | 0.900 | 0.056 | 0.000 |
| phi4-14b | appalachian | hybrid_naive | 10 | ppi | 0.971 | 0.900 | 0.043 | 0.000 |
| phi4-14b | appalachian | hybrid_naive | 10 | ppi++ | 0.909 | 0.900 | 0.034 | 0.002 |
| phi4-14b | appalachian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| phi4-14b | appalachian | hybrid_naive | 20 | classical | 0.940 | 0.900 | 0.041 | 0.000 |
| phi4-14b | appalachian | hybrid_naive | 20 | ppi | 0.954 | 0.900 | 0.043 | 0.000 |
| phi4-14b | appalachian | hybrid_naive | 20 | ppi++ | 0.971 | 0.900 | 0.029 | 0.001 |
| phi4-14b | appalachian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| phi4-14b | appalachian | hybrid_sae_need | 5 | classical | 0.804 | 0.900 | 0.073 | 0.001 |
| phi4-14b | appalachian | hybrid_sae_need | 5 | ppi | 0.984 | 0.900 | 0.047 | 0.000 |
| phi4-14b | appalachian | hybrid_sae_need | 5 | ppi++ | 0.824 | 0.900 | 0.039 | 0.004 |
| phi4-14b | appalachian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| phi4-14b | appalachian | hybrid_sae_need | 10 | classical | 0.880 | 0.900 | 0.056 | 0.000 |
| phi4-14b | appalachian | hybrid_sae_need | 10 | ppi | 0.975 | 0.900 | 0.043 | 0.000 |
| phi4-14b | appalachian | hybrid_sae_need | 10 | ppi++ | 0.911 | 0.900 | 0.034 | 0.002 |
| phi4-14b | appalachian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| phi4-14b | appalachian | hybrid_sae_need | 20 | classical | 0.940 | 0.900 | 0.041 | 0.000 |
| phi4-14b | appalachian | hybrid_sae_need | 20 | ppi | 0.953 | 0.900 | 0.043 | 0.000 |
| phi4-14b | appalachian | hybrid_sae_need | 20 | ppi++ | 0.973 | 0.900 | 0.029 | 0.001 |
| phi4-14b | appalachian | judge_naive | 5 | prediction_only | 0.500 | 0.900 | 0.043 | 0.016 |
| phi4-14b | appalachian | judge_naive | 5 | classical | 0.804 | 0.900 | 0.073 | 0.001 |
| phi4-14b | appalachian | judge_naive | 5 | ppi | 0.861 | 0.900 | 0.140 | 0.002 |
| phi4-14b | appalachian | judge_naive | 5 | ppi++ | 0.769 | 0.900 | 0.066 | 0.003 |
| phi4-14b | appalachian | judge_naive | 10 | prediction_only | 0.500 | 0.900 | 0.043 | 0.016 |
| phi4-14b | appalachian | judge_naive | 10 | classical | 0.880 | 0.900 | 0.056 | 0.000 |
| phi4-14b | appalachian | judge_naive | 10 | ppi | 0.890 | 0.900 | 0.110 | 0.001 |
| phi4-14b | appalachian | judge_naive | 10 | ppi++ | 0.865 | 0.900 | 0.052 | 0.002 |
| phi4-14b | appalachian | judge_naive | 20 | prediction_only | 0.500 | 0.900 | 0.043 | 0.016 |
| phi4-14b | appalachian | judge_naive | 20 | classical | 0.940 | 0.900 | 0.041 | 0.000 |
| phi4-14b | appalachian | judge_naive | 20 | ppi | 0.900 | 0.900 | 0.090 | 0.001 |
| phi4-14b | appalachian | judge_naive | 20 | ppi++ | 0.937 | 0.900 | 0.040 | 0.001 |
| phi4-14b | appalachian | judge_sae_need | 5 | prediction_only | 0.875 | 0.900 | 0.024 | 0.003 |
| phi4-14b | appalachian | judge_sae_need | 5 | classical | 0.804 | 0.900 | 0.073 | 0.001 |
| phi4-14b | appalachian | judge_sae_need | 5 | ppi | 0.910 | 0.900 | 0.074 | 0.001 |
| phi4-14b | appalachian | judge_sae_need | 5 | ppi++ | 0.776 | 0.900 | 0.058 | 0.003 |
| phi4-14b | appalachian | judge_sae_need | 10 | prediction_only | 0.875 | 0.900 | 0.024 | 0.003 |
| phi4-14b | appalachian | judge_sae_need | 10 | classical | 0.880 | 0.900 | 0.056 | 0.000 |
| phi4-14b | appalachian | judge_sae_need | 10 | ppi | 0.923 | 0.900 | 0.060 | 0.001 |
| phi4-14b | appalachian | judge_sae_need | 10 | ppi++ | 0.869 | 0.900 | 0.047 | 0.002 |
| phi4-14b | appalachian | judge_sae_need | 20 | prediction_only | 0.875 | 0.900 | 0.024 | 0.003 |
| phi4-14b | appalachian | judge_sae_need | 20 | classical | 0.940 | 0.900 | 0.041 | 0.000 |
| phi4-14b | appalachian | judge_sae_need | 20 | ppi | 0.934 | 0.900 | 0.050 | 0.000 |
| phi4-14b | appalachian | judge_sae_need | 20 | ppi++ | 0.940 | 0.900 | 0.036 | 0.001 |
| qwen2.5-14b | appalachian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| qwen2.5-14b | appalachian | hybrid_naive | 5 | classical | 0.804 | 0.900 | 0.073 | 0.001 |
| qwen2.5-14b | appalachian | hybrid_naive | 5 | ppi | 0.982 | 0.900 | 0.045 | 0.000 |
| qwen2.5-14b | appalachian | hybrid_naive | 5 | ppi++ | 0.827 | 0.900 | 0.037 | 0.004 |
| qwen2.5-14b | appalachian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| qwen2.5-14b | appalachian | hybrid_naive | 10 | classical | 0.880 | 0.900 | 0.056 | 0.000 |
| qwen2.5-14b | appalachian | hybrid_naive | 10 | ppi | 0.979 | 0.900 | 0.042 | 0.000 |
| qwen2.5-14b | appalachian | hybrid_naive | 10 | ppi++ | 0.911 | 0.900 | 0.033 | 0.003 |
| qwen2.5-14b | appalachian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| qwen2.5-14b | appalachian | hybrid_naive | 20 | classical | 0.940 | 0.900 | 0.041 | 0.000 |
| qwen2.5-14b | appalachian | hybrid_naive | 20 | ppi | 0.957 | 0.900 | 0.042 | 0.000 |
| qwen2.5-14b | appalachian | hybrid_naive | 20 | ppi++ | 0.972 | 0.900 | 0.028 | 0.002 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 5 | classical | 0.804 | 0.900 | 0.073 | 0.001 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 5 | ppi | 0.983 | 0.900 | 0.046 | 0.000 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 5 | ppi++ | 0.827 | 0.900 | 0.038 | 0.004 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 10 | classical | 0.880 | 0.900 | 0.056 | 0.000 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 10 | ppi | 0.975 | 0.900 | 0.043 | 0.000 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 10 | ppi++ | 0.910 | 0.900 | 0.033 | 0.003 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.030 | 0.002 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 20 | classical | 0.940 | 0.900 | 0.041 | 0.000 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 20 | ppi | 0.954 | 0.900 | 0.043 | 0.000 |
| qwen2.5-14b | appalachian | hybrid_sae_need | 20 | ppi++ | 0.971 | 0.900 | 0.028 | 0.002 |
| qwen2.5-14b | appalachian | judge_naive | 5 | prediction_only | 0.000 | 0.900 | 0.054 | 0.074 |
| qwen2.5-14b | appalachian | judge_naive | 5 | classical | 0.804 | 0.900 | 0.073 | 0.001 |
| qwen2.5-14b | appalachian | judge_naive | 5 | ppi | 0.819 | 0.900 | 0.174 | 0.002 |
| qwen2.5-14b | appalachian | judge_naive | 5 | ppi++ | 0.762 | 0.900 | 0.067 | 0.002 |
| qwen2.5-14b | appalachian | judge_naive | 10 | prediction_only | 0.000 | 0.900 | 0.054 | 0.074 |
| qwen2.5-14b | appalachian | judge_naive | 10 | classical | 0.880 | 0.900 | 0.056 | 0.000 |
| qwen2.5-14b | appalachian | judge_naive | 10 | ppi | 0.866 | 0.900 | 0.136 | 0.002 |
| qwen2.5-14b | appalachian | judge_naive | 10 | ppi++ | 0.860 | 0.900 | 0.053 | 0.001 |
| qwen2.5-14b | appalachian | judge_naive | 20 | prediction_only | 0.000 | 0.900 | 0.054 | 0.074 |
| qwen2.5-14b | appalachian | judge_naive | 20 | classical | 0.940 | 0.900 | 0.041 | 0.000 |
| qwen2.5-14b | appalachian | judge_naive | 20 | ppi | 0.900 | 0.900 | 0.112 | 0.002 |
| qwen2.5-14b | appalachian | judge_naive | 20 | ppi++ | 0.937 | 0.900 | 0.040 | 0.000 |
| qwen2.5-14b | appalachian | judge_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.025 | 0.003 |
| qwen2.5-14b | appalachian | judge_sae_need | 5 | classical | 0.804 | 0.900 | 0.073 | 0.001 |
| qwen2.5-14b | appalachian | judge_sae_need | 5 | ppi | 0.901 | 0.900 | 0.077 | 0.001 |
| qwen2.5-14b | appalachian | judge_sae_need | 5 | ppi++ | 0.779 | 0.900 | 0.059 | 0.004 |
| qwen2.5-14b | appalachian | judge_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.025 | 0.003 |
| qwen2.5-14b | appalachian | judge_sae_need | 10 | classical | 0.880 | 0.900 | 0.056 | 0.000 |
| qwen2.5-14b | appalachian | judge_sae_need | 10 | ppi | 0.917 | 0.900 | 0.062 | 0.001 |
| qwen2.5-14b | appalachian | judge_sae_need | 10 | ppi++ | 0.864 | 0.900 | 0.048 | 0.003 |
| qwen2.5-14b | appalachian | judge_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.025 | 0.003 |
| qwen2.5-14b | appalachian | judge_sae_need | 20 | classical | 0.940 | 0.900 | 0.041 | 0.000 |
| qwen2.5-14b | appalachian | judge_sae_need | 20 | ppi | 0.936 | 0.900 | 0.052 | 0.000 |
| qwen2.5-14b | appalachian | judge_sae_need | 20 | ppi++ | 0.941 | 0.900 | 0.037 | 0.001 |
| phi4-14b | chicano | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.041 | 0.004 |
| phi4-14b | chicano | hybrid_naive | 5 | classical | 0.846 | 0.900 | 0.055 | 0.001 |
| phi4-14b | chicano | hybrid_naive | 5 | ppi | 0.930 | 0.900 | 0.059 | 0.001 |
| phi4-14b | chicano | hybrid_naive | 5 | ppi++ | 0.827 | 0.900 | 0.033 | 0.005 |
| phi4-14b | chicano | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.041 | 0.004 |
| phi4-14b | chicano | hybrid_naive | 10 | classical | 0.919 | 0.900 | 0.043 | 0.000 |
| phi4-14b | chicano | hybrid_naive | 10 | ppi | 0.889 | 0.900 | 0.069 | 0.001 |
| phi4-14b | chicano | hybrid_naive | 10 | ppi++ | 0.939 | 0.900 | 0.034 | 0.002 |
| phi4-14b | chicano | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.040 | 0.004 |
| phi4-14b | chicano | hybrid_sae_need | 5 | classical | 0.846 | 0.900 | 0.055 | 0.001 |
| phi4-14b | chicano | hybrid_sae_need | 5 | ppi | 0.942 | 0.900 | 0.057 | 0.001 |
| phi4-14b | chicano | hybrid_sae_need | 5 | ppi++ | 0.835 | 0.900 | 0.033 | 0.005 |
| phi4-14b | chicano | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.040 | 0.004 |
| phi4-14b | chicano | hybrid_sae_need | 10 | classical | 0.919 | 0.900 | 0.043 | 0.000 |
| phi4-14b | chicano | hybrid_sae_need | 10 | ppi | 0.899 | 0.900 | 0.067 | 0.001 |
| phi4-14b | chicano | hybrid_sae_need | 10 | ppi++ | 0.941 | 0.900 | 0.033 | 0.002 |
| phi4-14b | chicano | judge_naive | 5 | prediction_only | 0.875 | 0.900 | 0.051 | 0.007 |
| phi4-14b | chicano | judge_naive | 5 | classical | 0.846 | 0.900 | 0.055 | 0.001 |
| phi4-14b | chicano | judge_naive | 5 | ppi | 0.905 | 0.900 | 0.106 | 0.001 |
| phi4-14b | chicano | judge_naive | 5 | ppi++ | 0.819 | 0.900 | 0.048 | 0.003 |
| phi4-14b | chicano | judge_naive | 10 | prediction_only | 0.875 | 0.900 | 0.051 | 0.007 |
| phi4-14b | chicano | judge_naive | 10 | classical | 0.919 | 0.900 | 0.043 | 0.000 |
| phi4-14b | chicano | judge_naive | 10 | ppi | 0.908 | 0.900 | 0.105 | 0.001 |
| phi4-14b | chicano | judge_naive | 10 | ppi++ | 0.925 | 0.900 | 0.041 | 0.001 |
| phi4-14b | chicano | judge_sae_need | 5 | prediction_only | 0.750 | 0.900 | 0.029 | 0.010 |
| phi4-14b | chicano | judge_sae_need | 5 | classical | 0.846 | 0.900 | 0.055 | 0.001 |
| phi4-14b | chicano | judge_sae_need | 5 | ppi | 0.945 | 0.900 | 0.068 | 0.001 |
| phi4-14b | chicano | judge_sae_need | 5 | ppi++ | 0.833 | 0.900 | 0.044 | 0.003 |
| phi4-14b | chicano | judge_sae_need | 10 | prediction_only | 0.750 | 0.900 | 0.029 | 0.010 |
| phi4-14b | chicano | judge_sae_need | 10 | classical | 0.919 | 0.900 | 0.043 | 0.000 |
| phi4-14b | chicano | judge_sae_need | 10 | ppi | 0.959 | 0.900 | 0.064 | 0.000 |
| phi4-14b | chicano | judge_sae_need | 10 | ppi++ | 0.927 | 0.900 | 0.038 | 0.002 |
| qwen2.5-14b | chicano | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.042 | 0.007 |
| qwen2.5-14b | chicano | hybrid_naive | 5 | classical | 0.846 | 0.900 | 0.055 | 0.001 |
| qwen2.5-14b | chicano | hybrid_naive | 5 | ppi | 0.921 | 0.900 | 0.063 | 0.001 |
| qwen2.5-14b | chicano | hybrid_naive | 5 | ppi++ | 0.822 | 0.900 | 0.036 | 0.006 |
| qwen2.5-14b | chicano | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.042 | 0.007 |
| qwen2.5-14b | chicano | hybrid_naive | 10 | classical | 0.919 | 0.900 | 0.043 | 0.000 |
| qwen2.5-14b | chicano | hybrid_naive | 10 | ppi | 0.863 | 0.900 | 0.073 | 0.000 |
| qwen2.5-14b | chicano | hybrid_naive | 10 | ppi++ | 0.938 | 0.900 | 0.035 | 0.002 |
| qwen2.5-14b | chicano | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.039 | 0.003 |
| qwen2.5-14b | chicano | hybrid_sae_need | 5 | classical | 0.846 | 0.900 | 0.055 | 0.001 |
| qwen2.5-14b | chicano | hybrid_sae_need | 5 | ppi | 0.940 | 0.900 | 0.053 | 0.001 |
| qwen2.5-14b | chicano | hybrid_sae_need | 5 | ppi++ | 0.830 | 0.900 | 0.032 | 0.006 |
| qwen2.5-14b | chicano | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.039 | 0.003 |
| qwen2.5-14b | chicano | hybrid_sae_need | 10 | classical | 0.919 | 0.900 | 0.043 | 0.000 |
| qwen2.5-14b | chicano | hybrid_sae_need | 10 | ppi | 0.883 | 0.900 | 0.064 | 0.001 |
| qwen2.5-14b | chicano | hybrid_sae_need | 10 | ppi++ | 0.942 | 0.900 | 0.033 | 0.002 |
| qwen2.5-14b | chicano | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.045 | 0.010 |
| qwen2.5-14b | chicano | judge_naive | 5 | classical | 0.846 | 0.900 | 0.055 | 0.001 |
| qwen2.5-14b | chicano | judge_naive | 5 | ppi | 0.896 | 0.900 | 0.111 | 0.001 |
| qwen2.5-14b | chicano | judge_naive | 5 | ppi++ | 0.816 | 0.900 | 0.053 | 0.001 |
| qwen2.5-14b | chicano | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.045 | 0.010 |
| qwen2.5-14b | chicano | judge_naive | 10 | classical | 0.919 | 0.900 | 0.043 | 0.000 |
| qwen2.5-14b | chicano | judge_naive | 10 | ppi | 0.918 | 0.900 | 0.104 | 0.001 |
| qwen2.5-14b | chicano | judge_naive | 10 | ppi++ | 0.921 | 0.900 | 0.043 | 0.000 |
| qwen2.5-14b | chicano | judge_sae_need | 5 | prediction_only | 0.750 | 0.900 | 0.026 | 0.011 |
| qwen2.5-14b | chicano | judge_sae_need | 5 | classical | 0.846 | 0.900 | 0.055 | 0.001 |
| qwen2.5-14b | chicano | judge_sae_need | 5 | ppi | 0.866 | 0.900 | 0.073 | 0.001 |
| qwen2.5-14b | chicano | judge_sae_need | 5 | ppi++ | 0.822 | 0.900 | 0.050 | 0.002 |
| qwen2.5-14b | chicano | judge_sae_need | 10 | prediction_only | 0.750 | 0.900 | 0.026 | 0.011 |
| qwen2.5-14b | chicano | judge_sae_need | 10 | classical | 0.919 | 0.900 | 0.043 | 0.000 |
| qwen2.5-14b | chicano | judge_sae_need | 10 | ppi | 0.924 | 0.900 | 0.067 | 0.000 |
| qwen2.5-14b | chicano | judge_sae_need | 10 | ppi++ | 0.921 | 0.900 | 0.042 | 0.001 |
| phi4-14b | indian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.027 | 0.006 |
| phi4-14b | indian | hybrid_naive | 5 | classical | 0.836 | 0.900 | 0.092 | 0.002 |
| phi4-14b | indian | hybrid_naive | 5 | ppi | 0.969 | 0.900 | 0.053 | 0.001 |
| phi4-14b | indian | hybrid_naive | 5 | ppi++ | 0.842 | 0.900 | 0.047 | 0.002 |
| phi4-14b | indian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.027 | 0.006 |
| phi4-14b | indian | hybrid_naive | 10 | classical | 0.876 | 0.900 | 0.071 | 0.001 |
| phi4-14b | indian | hybrid_naive | 10 | ppi | 0.966 | 0.900 | 0.047 | 0.001 |
| phi4-14b | indian | hybrid_naive | 10 | ppi++ | 0.905 | 0.900 | 0.040 | 0.002 |
| phi4-14b | indian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.027 | 0.006 |
| phi4-14b | indian | hybrid_naive | 20 | classical | 0.926 | 0.900 | 0.053 | 0.001 |
| phi4-14b | indian | hybrid_naive | 20 | ppi | 0.959 | 0.900 | 0.042 | 0.000 |
| phi4-14b | indian | hybrid_naive | 20 | ppi++ | 0.952 | 0.900 | 0.034 | 0.001 |
| phi4-14b | indian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.028 | 0.006 |
| phi4-14b | indian | hybrid_sae_need | 5 | classical | 0.836 | 0.900 | 0.092 | 0.002 |
| phi4-14b | indian | hybrid_sae_need | 5 | ppi | 0.978 | 0.900 | 0.054 | 0.001 |
| phi4-14b | indian | hybrid_sae_need | 5 | ppi++ | 0.849 | 0.900 | 0.047 | 0.002 |
| phi4-14b | indian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.028 | 0.006 |
| phi4-14b | indian | hybrid_sae_need | 10 | classical | 0.876 | 0.900 | 0.071 | 0.001 |
| phi4-14b | indian | hybrid_sae_need | 10 | ppi | 0.969 | 0.900 | 0.047 | 0.001 |
| phi4-14b | indian | hybrid_sae_need | 10 | ppi++ | 0.910 | 0.900 | 0.040 | 0.002 |
| phi4-14b | indian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.028 | 0.006 |
| phi4-14b | indian | hybrid_sae_need | 20 | classical | 0.926 | 0.900 | 0.053 | 0.001 |
| phi4-14b | indian | hybrid_sae_need | 20 | ppi | 0.964 | 0.900 | 0.043 | 0.000 |
| phi4-14b | indian | hybrid_sae_need | 20 | ppi++ | 0.956 | 0.900 | 0.034 | 0.001 |
| phi4-14b | indian | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.034 | 0.006 |
| phi4-14b | indian | judge_naive | 5 | classical | 0.836 | 0.900 | 0.092 | 0.002 |
| phi4-14b | indian | judge_naive | 5 | ppi | 0.863 | 0.900 | 0.136 | 0.002 |
| phi4-14b | indian | judge_naive | 5 | ppi++ | 0.800 | 0.900 | 0.081 | 0.002 |
| phi4-14b | indian | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.034 | 0.006 |
| phi4-14b | indian | judge_naive | 10 | classical | 0.876 | 0.900 | 0.071 | 0.001 |
| phi4-14b | indian | judge_naive | 10 | ppi | 0.884 | 0.900 | 0.105 | 0.001 |
| phi4-14b | indian | judge_naive | 10 | ppi++ | 0.856 | 0.900 | 0.064 | 0.001 |
| phi4-14b | indian | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.034 | 0.006 |
| phi4-14b | indian | judge_naive | 20 | classical | 0.926 | 0.900 | 0.053 | 0.001 |
| phi4-14b | indian | judge_naive | 20 | ppi | 0.907 | 0.900 | 0.082 | 0.001 |
| phi4-14b | indian | judge_naive | 20 | ppi++ | 0.911 | 0.900 | 0.049 | 0.001 |
| phi4-14b | indian | judge_sae_need | 5 | prediction_only | 0.750 | 0.900 | 0.023 | 0.008 |
| phi4-14b | indian | judge_sae_need | 5 | classical | 0.836 | 0.900 | 0.092 | 0.002 |
| phi4-14b | indian | judge_sae_need | 5 | ppi | 0.860 | 0.900 | 0.086 | 0.001 |
| phi4-14b | indian | judge_sae_need | 5 | ppi++ | 0.810 | 0.900 | 0.070 | 0.004 |
| phi4-14b | indian | judge_sae_need | 10 | prediction_only | 0.750 | 0.900 | 0.023 | 0.008 |
| phi4-14b | indian | judge_sae_need | 10 | classical | 0.876 | 0.900 | 0.071 | 0.001 |
| phi4-14b | indian | judge_sae_need | 10 | ppi | 0.892 | 0.900 | 0.068 | 0.001 |
| phi4-14b | indian | judge_sae_need | 10 | ppi++ | 0.864 | 0.900 | 0.057 | 0.003 |
| phi4-14b | indian | judge_sae_need | 20 | prediction_only | 0.750 | 0.900 | 0.023 | 0.008 |
| phi4-14b | indian | judge_sae_need | 20 | classical | 0.926 | 0.900 | 0.053 | 0.001 |
| phi4-14b | indian | judge_sae_need | 20 | ppi | 0.929 | 0.900 | 0.054 | 0.001 |
| phi4-14b | indian | judge_sae_need | 20 | ppi++ | 0.925 | 0.900 | 0.045 | 0.002 |
| qwen2.5-14b | indian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.028 | 0.006 |
| qwen2.5-14b | indian | hybrid_naive | 5 | classical | 0.836 | 0.900 | 0.092 | 0.002 |
| qwen2.5-14b | indian | hybrid_naive | 5 | ppi | 0.978 | 0.900 | 0.052 | 0.001 |
| qwen2.5-14b | indian | hybrid_naive | 5 | ppi++ | 0.851 | 0.900 | 0.046 | 0.002 |
| qwen2.5-14b | indian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.028 | 0.006 |
| qwen2.5-14b | indian | hybrid_naive | 10 | classical | 0.876 | 0.900 | 0.071 | 0.001 |
| qwen2.5-14b | indian | hybrid_naive | 10 | ppi | 0.970 | 0.900 | 0.046 | 0.000 |
| qwen2.5-14b | indian | hybrid_naive | 10 | ppi++ | 0.909 | 0.900 | 0.040 | 0.002 |
| qwen2.5-14b | indian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.028 | 0.006 |
| qwen2.5-14b | indian | hybrid_naive | 20 | classical | 0.926 | 0.900 | 0.053 | 0.001 |
| qwen2.5-14b | indian | hybrid_naive | 20 | ppi | 0.967 | 0.900 | 0.042 | 0.000 |
| qwen2.5-14b | indian | hybrid_naive | 20 | ppi++ | 0.960 | 0.900 | 0.034 | 0.001 |
| qwen2.5-14b | indian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.028 | 0.006 |
| qwen2.5-14b | indian | hybrid_sae_need | 5 | classical | 0.836 | 0.900 | 0.092 | 0.002 |
| qwen2.5-14b | indian | hybrid_sae_need | 5 | ppi | 0.983 | 0.900 | 0.052 | 0.000 |
| qwen2.5-14b | indian | hybrid_sae_need | 5 | ppi++ | 0.857 | 0.900 | 0.046 | 0.002 |
| qwen2.5-14b | indian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.028 | 0.006 |
| qwen2.5-14b | indian | hybrid_sae_need | 10 | classical | 0.876 | 0.900 | 0.071 | 0.001 |
| qwen2.5-14b | indian | hybrid_sae_need | 10 | ppi | 0.976 | 0.900 | 0.046 | 0.000 |
| qwen2.5-14b | indian | hybrid_sae_need | 10 | ppi++ | 0.916 | 0.900 | 0.040 | 0.002 |
| qwen2.5-14b | indian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.028 | 0.006 |
| qwen2.5-14b | indian | hybrid_sae_need | 20 | classical | 0.926 | 0.900 | 0.053 | 0.001 |
| qwen2.5-14b | indian | hybrid_sae_need | 20 | ppi | 0.968 | 0.900 | 0.042 | 0.000 |
| qwen2.5-14b | indian | hybrid_sae_need | 20 | ppi++ | 0.960 | 0.900 | 0.033 | 0.001 |
| qwen2.5-14b | indian | judge_naive | 5 | prediction_only | 0.500 | 0.900 | 0.054 | 0.022 |
| qwen2.5-14b | indian | judge_naive | 5 | classical | 0.836 | 0.900 | 0.092 | 0.002 |
| qwen2.5-14b | indian | judge_naive | 5 | ppi | 0.865 | 0.900 | 0.198 | 0.002 |
| qwen2.5-14b | indian | judge_naive | 5 | ppi++ | 0.803 | 0.900 | 0.087 | 0.003 |
| qwen2.5-14b | indian | judge_naive | 10 | prediction_only | 0.500 | 0.900 | 0.054 | 0.022 |
| qwen2.5-14b | indian | judge_naive | 10 | classical | 0.876 | 0.900 | 0.071 | 0.001 |
| qwen2.5-14b | indian | judge_naive | 10 | ppi | 0.902 | 0.900 | 0.157 | 0.001 |
| qwen2.5-14b | indian | judge_naive | 10 | ppi++ | 0.851 | 0.900 | 0.067 | 0.002 |
| qwen2.5-14b | indian | judge_naive | 20 | prediction_only | 0.500 | 0.900 | 0.054 | 0.022 |
| qwen2.5-14b | indian | judge_naive | 20 | classical | 0.926 | 0.900 | 0.053 | 0.001 |
| qwen2.5-14b | indian | judge_naive | 20 | ppi | 0.902 | 0.900 | 0.123 | 0.001 |
| qwen2.5-14b | indian | judge_naive | 20 | ppi++ | 0.914 | 0.900 | 0.050 | 0.001 |
| qwen2.5-14b | indian | judge_sae_need | 5 | prediction_only | 0.875 | 0.900 | 0.024 | 0.008 |
| qwen2.5-14b | indian | judge_sae_need | 5 | classical | 0.836 | 0.900 | 0.092 | 0.002 |
| qwen2.5-14b | indian | judge_sae_need | 5 | ppi | 0.856 | 0.900 | 0.090 | 0.001 |
| qwen2.5-14b | indian | judge_sae_need | 5 | ppi++ | 0.812 | 0.900 | 0.070 | 0.003 |
| qwen2.5-14b | indian | judge_sae_need | 10 | prediction_only | 0.875 | 0.900 | 0.024 | 0.008 |
| qwen2.5-14b | indian | judge_sae_need | 10 | classical | 0.876 | 0.900 | 0.071 | 0.001 |
| qwen2.5-14b | indian | judge_sae_need | 10 | ppi | 0.891 | 0.900 | 0.071 | 0.001 |
| qwen2.5-14b | indian | judge_sae_need | 10 | ppi++ | 0.871 | 0.900 | 0.058 | 0.003 |
| qwen2.5-14b | indian | judge_sae_need | 20 | prediction_only | 0.875 | 0.900 | 0.024 | 0.008 |
| qwen2.5-14b | indian | judge_sae_need | 20 | classical | 0.926 | 0.900 | 0.053 | 0.001 |
| qwen2.5-14b | indian | judge_sae_need | 20 | ppi | 0.929 | 0.900 | 0.056 | 0.001 |
| qwen2.5-14b | indian | judge_sae_need | 20 | ppi++ | 0.920 | 0.900 | 0.045 | 0.002 |
| phi4-14b | nigerian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.023 | 0.002 |
| phi4-14b | nigerian | hybrid_naive | 5 | classical | 0.698 | 0.900 | 0.059 | 0.001 |
| phi4-14b | nigerian | hybrid_naive | 5 | ppi | 0.996 | 0.900 | 0.032 | 0.000 |
| phi4-14b | nigerian | hybrid_naive | 5 | ppi++ | 0.726 | 0.900 | 0.027 | 0.003 |
| phi4-14b | nigerian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.023 | 0.002 |
| phi4-14b | nigerian | hybrid_naive | 10 | classical | 0.817 | 0.900 | 0.047 | 0.000 |
| phi4-14b | nigerian | hybrid_naive | 10 | ppi | 0.987 | 0.900 | 0.030 | 0.000 |
| phi4-14b | nigerian | hybrid_naive | 10 | ppi++ | 0.841 | 0.900 | 0.025 | 0.003 |
| phi4-14b | nigerian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.023 | 0.002 |
| phi4-14b | nigerian | hybrid_naive | 20 | classical | 0.909 | 0.900 | 0.036 | 0.000 |
| phi4-14b | nigerian | hybrid_naive | 20 | ppi | 0.975 | 0.900 | 0.031 | 0.000 |
| phi4-14b | nigerian | hybrid_naive | 20 | ppi++ | 0.928 | 0.900 | 0.023 | 0.002 |
| phi4-14b | nigerian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.023 | 0.002 |
| phi4-14b | nigerian | hybrid_sae_need | 5 | classical | 0.698 | 0.900 | 0.059 | 0.001 |
| phi4-14b | nigerian | hybrid_sae_need | 5 | ppi | 0.997 | 0.900 | 0.032 | 0.000 |
| phi4-14b | nigerian | hybrid_sae_need | 5 | ppi++ | 0.728 | 0.900 | 0.027 | 0.003 |
| phi4-14b | nigerian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.023 | 0.002 |
| phi4-14b | nigerian | hybrid_sae_need | 10 | classical | 0.817 | 0.900 | 0.047 | 0.000 |
| phi4-14b | nigerian | hybrid_sae_need | 10 | ppi | 0.990 | 0.900 | 0.031 | 0.000 |
| phi4-14b | nigerian | hybrid_sae_need | 10 | ppi++ | 0.849 | 0.900 | 0.025 | 0.003 |
| phi4-14b | nigerian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.023 | 0.002 |
| phi4-14b | nigerian | hybrid_sae_need | 20 | classical | 0.909 | 0.900 | 0.036 | 0.000 |
| phi4-14b | nigerian | hybrid_sae_need | 20 | ppi | 0.977 | 0.900 | 0.031 | 0.000 |
| phi4-14b | nigerian | hybrid_sae_need | 20 | ppi++ | 0.929 | 0.900 | 0.023 | 0.002 |
| phi4-14b | nigerian | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.041 | 0.004 |
| phi4-14b | nigerian | judge_naive | 5 | classical | 0.698 | 0.900 | 0.059 | 0.001 |
| phi4-14b | nigerian | judge_naive | 5 | ppi | 0.887 | 0.900 | 0.131 | 0.002 |
| phi4-14b | nigerian | judge_naive | 5 | ppi++ | 0.670 | 0.900 | 0.054 | 0.002 |
| phi4-14b | nigerian | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.041 | 0.004 |
| phi4-14b | nigerian | judge_naive | 10 | classical | 0.817 | 0.900 | 0.047 | 0.000 |
| phi4-14b | nigerian | judge_naive | 10 | ppi | 0.900 | 0.900 | 0.104 | 0.001 |
| phi4-14b | nigerian | judge_naive | 10 | ppi++ | 0.793 | 0.900 | 0.044 | 0.001 |
| phi4-14b | nigerian | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.041 | 0.004 |
| phi4-14b | nigerian | judge_naive | 20 | classical | 0.909 | 0.900 | 0.036 | 0.000 |
| phi4-14b | nigerian | judge_naive | 20 | ppi | 0.907 | 0.900 | 0.085 | 0.001 |
| phi4-14b | nigerian | judge_naive | 20 | ppi++ | 0.897 | 0.900 | 0.035 | 0.000 |
| phi4-14b | nigerian | judge_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.017 | 0.004 |
| phi4-14b | nigerian | judge_sae_need | 5 | classical | 0.698 | 0.900 | 0.059 | 0.001 |
| phi4-14b | nigerian | judge_sae_need | 5 | ppi | 0.925 | 0.900 | 0.055 | 0.001 |
| phi4-14b | nigerian | judge_sae_need | 5 | ppi++ | 0.691 | 0.900 | 0.044 | 0.002 |
| phi4-14b | nigerian | judge_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.017 | 0.004 |
| phi4-14b | nigerian | judge_sae_need | 10 | classical | 0.817 | 0.900 | 0.047 | 0.000 |
| phi4-14b | nigerian | judge_sae_need | 10 | ppi | 0.944 | 0.900 | 0.045 | 0.001 |
| phi4-14b | nigerian | judge_sae_need | 10 | ppi++ | 0.807 | 0.900 | 0.037 | 0.001 |
| phi4-14b | nigerian | judge_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.017 | 0.004 |
| phi4-14b | nigerian | judge_sae_need | 20 | classical | 0.909 | 0.900 | 0.036 | 0.000 |
| phi4-14b | nigerian | judge_sae_need | 20 | ppi | 0.947 | 0.900 | 0.037 | 0.000 |
| phi4-14b | nigerian | judge_sae_need | 20 | ppi++ | 0.898 | 0.900 | 0.030 | 0.001 |
| qwen2.5-14b | nigerian | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.023 | 0.001 |
| qwen2.5-14b | nigerian | hybrid_naive | 5 | classical | 0.698 | 0.900 | 0.059 | 0.001 |
| qwen2.5-14b | nigerian | hybrid_naive | 5 | ppi | 0.991 | 0.900 | 0.031 | 0.000 |
| qwen2.5-14b | nigerian | hybrid_naive | 5 | ppi++ | 0.721 | 0.900 | 0.025 | 0.003 |
| qwen2.5-14b | nigerian | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.023 | 0.001 |
| qwen2.5-14b | nigerian | hybrid_naive | 10 | classical | 0.817 | 0.900 | 0.047 | 0.000 |
| qwen2.5-14b | nigerian | hybrid_naive | 10 | ppi | 0.983 | 0.900 | 0.029 | 0.000 |
| qwen2.5-14b | nigerian | hybrid_naive | 10 | ppi++ | 0.842 | 0.900 | 0.024 | 0.003 |
| qwen2.5-14b | nigerian | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.023 | 0.001 |
| qwen2.5-14b | nigerian | hybrid_naive | 20 | classical | 0.909 | 0.900 | 0.036 | 0.000 |
| qwen2.5-14b | nigerian | hybrid_naive | 20 | ppi | 0.972 | 0.900 | 0.030 | 0.000 |
| qwen2.5-14b | nigerian | hybrid_naive | 20 | ppi++ | 0.924 | 0.900 | 0.022 | 0.002 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.023 | 0.001 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 5 | classical | 0.698 | 0.900 | 0.059 | 0.001 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 5 | ppi | 0.994 | 0.900 | 0.030 | 0.000 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 5 | ppi++ | 0.726 | 0.900 | 0.025 | 0.003 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.023 | 0.001 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 10 | classical | 0.817 | 0.900 | 0.047 | 0.000 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 10 | ppi | 0.986 | 0.900 | 0.029 | 0.000 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 10 | ppi++ | 0.845 | 0.900 | 0.024 | 0.003 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.023 | 0.001 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 20 | classical | 0.909 | 0.900 | 0.036 | 0.000 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 20 | ppi | 0.977 | 0.900 | 0.030 | 0.000 |
| qwen2.5-14b | nigerian | hybrid_sae_need | 20 | ppi++ | 0.927 | 0.900 | 0.022 | 0.002 |
| qwen2.5-14b | nigerian | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.048 | 0.006 |
| qwen2.5-14b | nigerian | judge_naive | 5 | classical | 0.698 | 0.900 | 0.059 | 0.001 |
| qwen2.5-14b | nigerian | judge_naive | 5 | ppi | 0.918 | 0.900 | 0.141 | 0.002 |
| qwen2.5-14b | nigerian | judge_naive | 5 | ppi++ | 0.682 | 0.900 | 0.056 | 0.002 |
| qwen2.5-14b | nigerian | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.048 | 0.006 |
| qwen2.5-14b | nigerian | judge_naive | 10 | classical | 0.817 | 0.900 | 0.047 | 0.000 |
| qwen2.5-14b | nigerian | judge_naive | 10 | ppi | 0.933 | 0.900 | 0.116 | 0.001 |
| qwen2.5-14b | nigerian | judge_naive | 10 | ppi++ | 0.798 | 0.900 | 0.045 | 0.001 |
| qwen2.5-14b | nigerian | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.048 | 0.006 |
| qwen2.5-14b | nigerian | judge_naive | 20 | classical | 0.909 | 0.900 | 0.036 | 0.000 |
| qwen2.5-14b | nigerian | judge_naive | 20 | ppi | 0.913 | 0.900 | 0.099 | 0.001 |
| qwen2.5-14b | nigerian | judge_naive | 20 | ppi++ | 0.903 | 0.900 | 0.035 | 0.000 |
| qwen2.5-14b | nigerian | judge_sae_need | 5 | prediction_only | 0.750 | 0.900 | 0.019 | 0.006 |
| qwen2.5-14b | nigerian | judge_sae_need | 5 | classical | 0.698 | 0.900 | 0.059 | 0.001 |
| qwen2.5-14b | nigerian | judge_sae_need | 5 | ppi | 0.909 | 0.900 | 0.063 | 0.001 |
| qwen2.5-14b | nigerian | judge_sae_need | 5 | ppi++ | 0.677 | 0.900 | 0.046 | 0.002 |
| qwen2.5-14b | nigerian | judge_sae_need | 10 | prediction_only | 0.750 | 0.900 | 0.019 | 0.006 |
| qwen2.5-14b | nigerian | judge_sae_need | 10 | classical | 0.817 | 0.900 | 0.047 | 0.000 |
| qwen2.5-14b | nigerian | judge_sae_need | 10 | ppi | 0.932 | 0.900 | 0.051 | 0.001 |
| qwen2.5-14b | nigerian | judge_sae_need | 10 | ppi++ | 0.790 | 0.900 | 0.039 | 0.002 |
| qwen2.5-14b | nigerian | judge_sae_need | 20 | prediction_only | 0.750 | 0.900 | 0.019 | 0.006 |
| qwen2.5-14b | nigerian | judge_sae_need | 20 | classical | 0.909 | 0.900 | 0.036 | 0.000 |
| qwen2.5-14b | nigerian | judge_sae_need | 20 | ppi | 0.937 | 0.900 | 0.042 | 0.000 |
| qwen2.5-14b | nigerian | judge_sae_need | 20 | ppi++ | 0.897 | 0.900 | 0.031 | 0.001 |
| phi4-14b | singapore | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.028 | 0.004 |
| phi4-14b | singapore | hybrid_naive | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| phi4-14b | singapore | hybrid_naive | 5 | ppi | 0.994 | 0.900 | 0.042 | 0.000 |
| phi4-14b | singapore | hybrid_naive | 5 | ppi++ | 0.763 | 0.900 | 0.041 | 0.004 |
| phi4-14b | singapore | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.028 | 0.004 |
| phi4-14b | singapore | hybrid_naive | 10 | classical | 0.837 | 0.900 | 0.073 | 0.001 |
| phi4-14b | singapore | hybrid_naive | 10 | ppi | 0.996 | 0.900 | 0.038 | 0.000 |
| phi4-14b | singapore | hybrid_naive | 10 | ppi++ | 0.864 | 0.900 | 0.036 | 0.004 |
| phi4-14b | singapore | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.028 | 0.004 |
| phi4-14b | singapore | hybrid_naive | 20 | classical | 0.897 | 0.900 | 0.055 | 0.000 |
| phi4-14b | singapore | hybrid_naive | 20 | ppi | 0.993 | 0.900 | 0.037 | 0.000 |
| phi4-14b | singapore | hybrid_naive | 20 | ppi++ | 0.935 | 0.900 | 0.032 | 0.003 |
| phi4-14b | singapore | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.029 | 0.003 |
| phi4-14b | singapore | hybrid_sae_need | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| phi4-14b | singapore | hybrid_sae_need | 5 | ppi | 0.997 | 0.900 | 0.042 | 0.000 |
| phi4-14b | singapore | hybrid_sae_need | 5 | ppi++ | 0.764 | 0.900 | 0.039 | 0.005 |
| phi4-14b | singapore | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.029 | 0.003 |
| phi4-14b | singapore | hybrid_sae_need | 10 | classical | 0.837 | 0.900 | 0.073 | 0.001 |
| phi4-14b | singapore | hybrid_sae_need | 10 | ppi | 0.998 | 0.900 | 0.039 | 0.000 |
| phi4-14b | singapore | hybrid_sae_need | 10 | ppi++ | 0.864 | 0.900 | 0.035 | 0.004 |
| phi4-14b | singapore | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.029 | 0.003 |
| phi4-14b | singapore | hybrid_sae_need | 20 | classical | 0.897 | 0.900 | 0.055 | 0.000 |
| phi4-14b | singapore | hybrid_sae_need | 20 | ppi | 0.993 | 0.900 | 0.038 | 0.000 |
| phi4-14b | singapore | hybrid_sae_need | 20 | ppi++ | 0.934 | 0.900 | 0.031 | 0.003 |
| phi4-14b | singapore | judge_naive | 5 | prediction_only | 1.000 | 0.900 | 0.041 | 0.005 |
| phi4-14b | singapore | judge_naive | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| phi4-14b | singapore | judge_naive | 5 | ppi | 0.861 | 0.900 | 0.147 | 0.002 |
| phi4-14b | singapore | judge_naive | 5 | ppi++ | 0.711 | 0.900 | 0.078 | 0.002 |
| phi4-14b | singapore | judge_naive | 10 | prediction_only | 1.000 | 0.900 | 0.041 | 0.005 |
| phi4-14b | singapore | judge_naive | 10 | classical | 0.837 | 0.900 | 0.073 | 0.001 |
| phi4-14b | singapore | judge_naive | 10 | ppi | 0.896 | 0.900 | 0.115 | 0.001 |
| phi4-14b | singapore | judge_naive | 10 | ppi++ | 0.822 | 0.900 | 0.065 | 0.002 |
| phi4-14b | singapore | judge_naive | 20 | prediction_only | 1.000 | 0.900 | 0.041 | 0.005 |
| phi4-14b | singapore | judge_naive | 20 | classical | 0.897 | 0.900 | 0.055 | 0.000 |
| phi4-14b | singapore | judge_naive | 20 | ppi | 0.914 | 0.900 | 0.091 | 0.001 |
| phi4-14b | singapore | judge_naive | 20 | ppi++ | 0.889 | 0.900 | 0.051 | 0.001 |
| phi4-14b | singapore | judge_sae_need | 5 | prediction_only | 0.875 | 0.900 | 0.024 | 0.006 |
| phi4-14b | singapore | judge_sae_need | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| phi4-14b | singapore | judge_sae_need | 5 | ppi | 0.910 | 0.900 | 0.076 | 0.001 |
| phi4-14b | singapore | judge_sae_need | 5 | ppi++ | 0.725 | 0.900 | 0.063 | 0.004 |
| phi4-14b | singapore | judge_sae_need | 10 | prediction_only | 0.875 | 0.900 | 0.024 | 0.006 |
| phi4-14b | singapore | judge_sae_need | 10 | classical | 0.837 | 0.900 | 0.073 | 0.001 |
| phi4-14b | singapore | judge_sae_need | 10 | ppi | 0.928 | 0.900 | 0.061 | 0.001 |
| phi4-14b | singapore | judge_sae_need | 10 | ppi++ | 0.824 | 0.900 | 0.053 | 0.004 |
| phi4-14b | singapore | judge_sae_need | 20 | prediction_only | 0.875 | 0.900 | 0.024 | 0.006 |
| phi4-14b | singapore | judge_sae_need | 20 | classical | 0.897 | 0.900 | 0.055 | 0.000 |
| phi4-14b | singapore | judge_sae_need | 20 | ppi | 0.956 | 0.900 | 0.050 | 0.000 |
| phi4-14b | singapore | judge_sae_need | 20 | ppi++ | 0.893 | 0.900 | 0.042 | 0.003 |
| qwen2.5-14b | singapore | hybrid_naive | 5 | prediction_only | 1.000 | 0.900 | 0.028 | 0.003 |
| qwen2.5-14b | singapore | hybrid_naive | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| qwen2.5-14b | singapore | hybrid_naive | 5 | ppi | 0.992 | 0.900 | 0.043 | 0.000 |
| qwen2.5-14b | singapore | hybrid_naive | 5 | ppi++ | 0.768 | 0.900 | 0.040 | 0.005 |
| qwen2.5-14b | singapore | hybrid_naive | 10 | prediction_only | 1.000 | 0.900 | 0.028 | 0.003 |
| qwen2.5-14b | singapore | hybrid_naive | 10 | classical | 0.837 | 0.900 | 0.073 | 0.001 |
| qwen2.5-14b | singapore | hybrid_naive | 10 | ppi | 0.994 | 0.900 | 0.039 | 0.000 |
| qwen2.5-14b | singapore | hybrid_naive | 10 | ppi++ | 0.860 | 0.900 | 0.036 | 0.004 |
| qwen2.5-14b | singapore | hybrid_naive | 20 | prediction_only | 1.000 | 0.900 | 0.028 | 0.003 |
| qwen2.5-14b | singapore | hybrid_naive | 20 | classical | 0.897 | 0.900 | 0.055 | 0.000 |
| qwen2.5-14b | singapore | hybrid_naive | 20 | ppi | 0.993 | 0.900 | 0.038 | 0.000 |
| qwen2.5-14b | singapore | hybrid_naive | 20 | ppi++ | 0.934 | 0.900 | 0.032 | 0.003 |
| qwen2.5-14b | singapore | hybrid_sae_need | 5 | prediction_only | 1.000 | 0.900 | 0.028 | 0.003 |
| qwen2.5-14b | singapore | hybrid_sae_need | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| qwen2.5-14b | singapore | hybrid_sae_need | 5 | ppi | 0.996 | 0.900 | 0.042 | 0.000 |
| qwen2.5-14b | singapore | hybrid_sae_need | 5 | ppi++ | 0.768 | 0.900 | 0.039 | 0.005 |
| qwen2.5-14b | singapore | hybrid_sae_need | 10 | prediction_only | 1.000 | 0.900 | 0.028 | 0.003 |
| qwen2.5-14b | singapore | hybrid_sae_need | 10 | classical | 0.837 | 0.900 | 0.073 | 0.001 |
| qwen2.5-14b | singapore | hybrid_sae_need | 10 | ppi | 0.996 | 0.900 | 0.038 | 0.000 |
| qwen2.5-14b | singapore | hybrid_sae_need | 10 | ppi++ | 0.865 | 0.900 | 0.035 | 0.004 |
| qwen2.5-14b | singapore | hybrid_sae_need | 20 | prediction_only | 1.000 | 0.900 | 0.028 | 0.003 |
| qwen2.5-14b | singapore | hybrid_sae_need | 20 | classical | 0.897 | 0.900 | 0.055 | 0.000 |
| qwen2.5-14b | singapore | hybrid_sae_need | 20 | ppi | 0.995 | 0.900 | 0.037 | 0.000 |
| qwen2.5-14b | singapore | hybrid_sae_need | 20 | ppi++ | 0.935 | 0.900 | 0.031 | 0.003 |
| qwen2.5-14b | singapore | judge_naive | 5 | prediction_only | 0.875 | 0.900 | 0.058 | 0.014 |
| qwen2.5-14b | singapore | judge_naive | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| qwen2.5-14b | singapore | judge_naive | 5 | ppi | 0.891 | 0.900 | 0.194 | 0.002 |
| qwen2.5-14b | singapore | judge_naive | 5 | ppi++ | 0.714 | 0.900 | 0.081 | 0.002 |
| qwen2.5-14b | singapore | judge_naive | 10 | prediction_only | 0.875 | 0.900 | 0.058 | 0.014 |
| qwen2.5-14b | singapore | judge_naive | 10 | classical | 0.837 | 0.900 | 0.073 | 0.001 |
| qwen2.5-14b | singapore | judge_naive | 10 | ppi | 0.916 | 0.900 | 0.155 | 0.002 |
| qwen2.5-14b | singapore | judge_naive | 10 | ppi++ | 0.820 | 0.900 | 0.067 | 0.002 |
| qwen2.5-14b | singapore | judge_naive | 20 | prediction_only | 0.875 | 0.900 | 0.058 | 0.014 |
| qwen2.5-14b | singapore | judge_naive | 20 | classical | 0.897 | 0.900 | 0.055 | 0.000 |
| qwen2.5-14b | singapore | judge_naive | 20 | ppi | 0.916 | 0.900 | 0.126 | 0.001 |
| qwen2.5-14b | singapore | judge_naive | 20 | ppi++ | 0.893 | 0.900 | 0.052 | 0.001 |
| qwen2.5-14b | singapore | judge_sae_need | 5 | prediction_only | 0.875 | 0.900 | 0.022 | 0.005 |
| qwen2.5-14b | singapore | judge_sae_need | 5 | classical | 0.750 | 0.900 | 0.092 | 0.001 |
| qwen2.5-14b | singapore | judge_sae_need | 5 | ppi | 0.893 | 0.900 | 0.082 | 0.001 |
| qwen2.5-14b | singapore | judge_sae_need | 5 | ppi++ | 0.735 | 0.900 | 0.066 | 0.003 |
| qwen2.5-14b | singapore | judge_sae_need | 10 | prediction_only | 0.875 | 0.900 | 0.022 | 0.005 |
| qwen2.5-14b | singapore | judge_sae_need | 10 | classical | 0.837 | 0.900 | 0.073 | 0.001 |
| qwen2.5-14b | singapore | judge_sae_need | 10 | ppi | 0.929 | 0.900 | 0.065 | 0.001 |
| qwen2.5-14b | singapore | judge_sae_need | 10 | ppi++ | 0.836 | 0.900 | 0.055 | 0.003 |
| qwen2.5-14b | singapore | judge_sae_need | 20 | prediction_only | 0.875 | 0.900 | 0.022 | 0.005 |
| qwen2.5-14b | singapore | judge_sae_need | 20 | classical | 0.897 | 0.900 | 0.055 | 0.000 |
| qwen2.5-14b | singapore | judge_sae_need | 20 | ppi | 0.950 | 0.900 | 0.052 | 0.000 |
| qwen2.5-14b | singapore | judge_sae_need | 20 | ppi++ | 0.894 | 0.900 | 0.044 | 0.003 |

Files: `rq2_gaps.csv`, `rq2_gap_inflation.csv`, `rq3_ppi.csv`, `queries.csv`, `summary.md`.
