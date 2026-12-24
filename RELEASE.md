# Release manifest: p01-dialect-llm-judges

Exported on 2026-12-24 (UTC) with `make_release.py` from the project's folder in the author's research repository, which is not itself published. Paths below are relative to this folder.

## Contents

| | Files | Size |
|---|---:|---:|
| Code and configs | 82 | 952.1 KiB |
| Vendored code | 8 | 23.1 KiB |
| Paper tables | 11 | 67.3 KiB |
| Derived data | 100 | 23.8 MiB |
| Saved runs | 627 | 273.4 MiB |
| **Total** (without this file) | **828** | **298.2 MiB** |

- Judge replies, which may quote MS MARCO passage text: the field `raw` in 21 files (judgments.jsonl) is kept as written, by the author's decision.
- Identity scan (author name, email, local paths): not run.

## Licences and terms

- **MS MARCO.** Microsoft's terms (read 2026-10-16): the data are "intended for non-commercial
  research purposes only ... made available free of charge without extending any license or
  other intellectual property rights", and Microsoft "may not own the underlying rights in the
  documents".
  - This package holds passage IDs, not passage text. `make data` (`scripts/prepare_trec_dl.py`)
    regenerates the text from `ir_datasets`; `make pool-passages`
    (`scripts/export_pool_passages.py`) adds the pooled passages NIST never judged.
  - The query rewrites (English-variety rewrites, standard-English controls, null edits) are
    derived from MS MARCO queries. They are released for non-commercial research use only;
    MS MARCO's terms apply to them, and no more permissive licence is granted for them.
- **UMBRELA prompt** (`configs/prompts/`): Apache License 2.0; its notice is kept in
  `configs/prompts/NOTICE.md`.
- **TREC DL qrels** (NIST) are public.
- **Meaning labels** come from the author and one volunteer; no data about the raters are
  included.
- **Code:** MIT License (`LICENSE`); the data terms are in `DATA_LICENSE.md`.
- **Other derived data:** CC BY 4.0, except where an upstream licence says otherwise.

## Saved runs

Each run directory the manuscript cites with a `% run: results/<name>/<timestamp>` comment, whole except for the exclusions under *Not included*.

| Run | Files | Size | Cited at |
|---|---:|---:|---|
| `results/a3-sensitivity/20261221T012838Z` | 7 | 311.3 KiB | paper/main.tex:855, paper/main.tex:857, paper/main.tex:909, paper/results_values.tex:147 and 10 more |
| `results/audit-score/20261014T215838Z` | 6 | 17.0 KiB | paper/main.tex:523 |
| `results/full-rq1-m1-a3/20261021T062127Z` | 22 | 4.8 MiB | paper/tables/tab_repro_models.tex:19 |
| `results/full-rq1-m1/20261018T003538Z` | 22 | 5.0 MiB | paper/tables/tab_repro_models.tex:10 |
| `results/full-rq1-m2-a3/20261021T072420Z` | 22 | 4.7 MiB | paper/tables/tab_repro_models.tex:20 |
| `results/full-rq1-m2/20261018T103959Z` | 22 | 4.7 MiB | paper/tables/tab_repro_models.tex:11 |
| `results/full-rq1-nofilter/20261014T181702Z` | 19 | 16.4 MiB | paper/main.tex:516, paper/main.tex:594, paper/tables/tab_repro_models.tex:4 |
| `results/full-rq1-p2-a3/20261021T074955Z` | 23 | 10.2 MiB | paper/tables/tab_repro_models.tex:21 |
| `results/full-rq1-p2/20261018T180435Z` | 23 | 9.8 MiB | paper/tables/tab_repro_models.tex:12 |
| `results/full-rq1-v2-a3-human/20261221T012413Z` | 23 | 22.8 MiB | paper/main.tex:60, paper/main.tex:729, paper/main.tex:737, paper/main.tex:740 and 91 more |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z` | 23 | 22.7 MiB | paper/main.tex:751, paper/tables/tab_repro_models.tex:38, paper/tables/tab_rq1_robustness.tex:2 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z` | 23 | 22.7 MiB | paper/main.tex:751, paper/tables/tab_repro_models.tex:37, paper/tables/tab_rq1_robustness.tex:2 |
| `results/full-rq1-v2-a3/20261021T035350Z` | 23 | 22.8 MiB | paper/main.tex:749, paper/revision_values.tex:38, paper/revision_values.tex:40, paper/tables/tab_repro_models.tex:18 and 1 more |
| `results/full-rq1-v2-human/20261221T012453Z` | 23 | 27.2 MiB | paper/tables/tab_a3_sensitivity.tex:3, paper/tables/tab_repro_models.tex:25, paper/tables/tab_rq1_robustness.tex:2 |
| `results/full-rq1-v2/20261017T091448Z` | 23 | 25.1 MiB | paper/main.tex:492, paper/tables/tab_repro_models.tex:6 |
| `results/full-rq1/20261016T125015Z` | 19 | 16.1 MiB | paper/tables/tab_repro_models.tex:5 |
| `results/full-rq2-a3/20261021T075133Z` | 24 | 8.3 MiB | paper/main.tex:60, paper/main.tex:843, paper/main.tex:849, paper/main.tex:859 and 11 more |
| `results/full-rq2-null-a3/20261021T093005Z` | 24 | 9.3 MiB | paper/main.tex:60, paper/main.tex:828, paper/main.tex:835, paper/main.tex:837 and 16 more |
| `results/full-rq2-null/20261017T205121Z` | 24 | 9.6 MiB | paper/tables/tab_repro_models.tex:8 |
| `results/full-rq2-null/20261221T012715Z` | 24 | 10.5 MiB | paper/main.tex:859, paper/tables/tab_repro_models.tex:27 |
| `results/full-rq2/20261016T125208Z` | 23 | 8.6 MiB | paper/tables/tab_repro_models.tex:7 |
| `results/full-rq2/20261221T012654Z` | 24 | 9.4 MiB | paper/main.tex:859, paper/tables/tab_repro_models.tex:26 |
| `results/meaning-check/20261221T013017Z` | 10 | 8.5 KiB | paper/main.tex:539, paper/main.tex:541, paper/main.tex:550, paper/main.tex:552 and 27 more |
| `results/parse-audit/20261019T154134Z` | 4 | 8.5 KiB | paper/tables/tab_repro_models.tex:15 |
| `results/parse-audit/20261020T000439Z` | 5 | 17.3 KiB | paper/tables/tab_repro_models.tex:16 |
| `results/parse-audit/20261020T001428Z` | 6 | 17.8 KiB | paper/main.tex:492, paper/main.tex:499, paper/tables/tab_repro_models.tex:17 |
| `results/parse-audit/20261221T012839Z` | 6 | 10.1 KiB | paper/tables/tab_repro_models.tex:28 |
| `results/pilot-dl19/20261014T022751Z` | 16 | 480.1 KiB | paper/main.tex:468, paper/tables/tab_repro_models.tex:3 |
| `results/power-pilot/20261016T151604Z` | 5 | 1.1 KiB | paper/main.tex:615, paper/main.tex:618, paper/tables/tab_repro_models.tex:14 |
| `results/repro/20261221T013020Z` | 5 | 25.1 KiB | paper/tables/tab_repro_models.tex:1 |
| `results/revision-2026-12/20261221T235928Z` | 4 | 16.1 KiB | paper/main.tex:759, paper/main.tex:774, paper/main.tex:820, paper/main.tex:835 and 1 more |
| `results/revision-2026-12/20261222T063132Z` | 5 | 29.3 KiB | paper/main.tex:783, paper/revision_values.tex:4, paper/revision_values.tex:6, paper/revision_values.tex:8 and 19 more |
| `results/rq1-mitigation/20261221T012539Z` | 11 | 74.1 KiB | paper/main.tex:814, paper/main.tex:816, paper/main.tex:820, paper/main.tex:822 and 22 more |
| `results/rq1-mitigation/20261221T012627Z` | 11 | 77.1 KiB | paper/tables/tab_a3_sensitivity.tex:5, paper/tables/tab_repro_models.tex:32 |
| `results/rq1-secondary/20261221T012533Z` | 7 | 253.8 KiB | paper/main.tex:796, paper/results_values.tex:107, paper/results_values.tex:109, paper/results_values.tex:207 and 2 more |
| `results/rq2-human-gaps/20261221T012800Z` | 7 | 238.7 KiB | paper/main.tex:60, paper/main.tex:840, paper/main.tex:851, paper/main.tex:859 and 13 more |
| `results/rq2-human-gaps/20261221T012823Z` | 7 | 238.7 KiB | paper/main.tex:859, paper/tables/tab_a3_sensitivity.tex:7, paper/tables/tab_repro_models.tex:34 |
| `results/rq2-judge-selection/20261221T012835Z` | 11 | 137.4 KiB | paper/main.tex:845, paper/results_values.tex:135, paper/results_values.tex:235, paper/tables/tab_repro_models.tex:35 |
| `results/runs-eval/20261016T011853Z` | 9 | 71.2 KiB | paper/main.tex:583 |
| `results/smoke-v2-models/20261017T091427Z` | 4 | 28.0 KiB | paper/main.tex:425, paper/tables/tab_repro_models.tex:13 |
| `results/test-retest/20261017T203107Z` | 5 | 158.5 KiB | paper/tables/tab_repro_models.tex:9 |
| `results/test-retest/20261022T065252Z` | 5 | 121.8 KiB | paper/main.tex:800, paper/results_values.tex:211 |
| `results/views/20261014T145047Z` | 13 | 173.8 KiB | paper/main.tex:326 |
| `results/repro/20261020T000859Z` | 5 | 12.0 KiB | added by the author (not cited) |

## Derived data

| Files | What | Count |
|---|---|---:|
| `data/README.md` | what each dataset is, its terms and how to rebuild it | 1 |
| `data/processed/*/queries.tsv` | query lists (TREC DL, MS MARCO queries) | 3 |
| `data/processed/*/qrels.txt` | NIST relevance labels: query ID, passage ID, grade | 3 |
| `data/processed/*/manifest.json` | export counts and SHA-256 checksums (no text) | 3 |
| `data/processed/*/pool_passages.json` | pool metadata: depth, systems, counts, checksums | 1 |
| `data/processed/*/variants_multivalue.jsonl` | Multi-VALUE English-variety rewrites | 2 |
| `data/processed/*/views/*.tsv` | per-variety query files used for the system runs | 7 |
| `data/processed/*/views/SOURCE.txt` | the run the query views come from | 1 |
| `data/processed/*/controls.jsonl` | standard-English controls and null edits | 1 |
| `data/processed/*/controls_candidates.jsonl` | every control candidate (query paraphrases) | 1 |
| `data/processed/*/meaning_check/**` | meaning-check sheets, keys and labels | 8 |
| `data/processed/*/audit/**` | meaning audit: sample, key, filter decisions, notes | 5 |
| `data/runs/README.md` | how the system runs were made | 1 |
| `data/runs/*/manifest.json` | system-run settings, versions and checksums | 7 |
| `data/runs/*/*.run` | system runs: ranked passage IDs and scores, no text | 56 |

## Changes made for this package

The project's own files are unchanged: the changes below are in this package only, and the
checksums under *Files* are those of the files as shipped.

### Vendored code

`vendor/researchkit/` (8 files) is a copy of `researchkit`, a helper library kept outside the project folder in the research repository this package comes from. Python finds it with `PYTHONPATH=src:vendor`, which the Makefile sets.

These lines pointed at the library's place in that repository and now point at `vendor/`:

| File | Line | Before | After |
|---|---:|---|---|
| `Makefile` | 63 | `export PYTHONPATH := src:$(ROOT)/shared/researchkit` | `export PYTHONPATH := src:vendor` |
| `scripts/a3_sensitivity.py` | 98 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `scripts/eval_runs.py` | 30 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `scripts/launch_full_rq1.sh` | 12 | `export PYTHONPATH=src:../../shared/researchkit IR_DATASETS_HOME=data/raw/ir_datasets` | `export PYTHONPATH=src:vendor IR_DATASETS_HOME=data/raw/ir_datasets` |
| `scripts/make_audit.py` | 29 | `sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared" / "researchkit"))` | `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vendor"))` |
| `scripts/make_controls.py` | 37 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `scripts/make_meaning_sheet.py` | 39 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `scripts/make_normalized.py` | 56 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `scripts/rq1_mitigation.py` | 82 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `scripts/rq1_secondary.py` | 61 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `scripts/rq2_human_gaps.py` | 66 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `scripts/rq2_judge_selection.py` | 67 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `scripts/score_meaning_check.py` | 65 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `scripts/smoke_v2_models.py` | 36 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `tests/conftest.py` | 1 | `"""Put the project package and shared/researchkit on sys.path, so tests run with plain` | `"""Put the project package and vendor on sys.path, so tests run with plain` |
| `tests/conftest.py` | 9 | `sys.path.insert(0, str(PROJECT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(PROJECT / "vendor"))` |
| `vendor/researchkit/__init__.py` | 5 | ``` Projects import this by adding ``shared/researchkit`` to ``sys.path`` (each ``` | ``` Projects import this by adding ``vendor`` to ``sys.path`` (each ``` |

### Local paths

Absolute paths in the provenance files of the saved runs (`*.json`, `*.yaml`, `*.yml`, `*.md`; 148 files checked) were replaced: `<repo>/` stands for the root of the research repository (this package is its folder `projects/p01-dialect-llm-judges/`), `<home>/` for the home folder.

| File | Paths replaced |
|---|---:|
| `results/full-rq1-m1-a3/20261021T062127Z/meta.json` | 1 |
| `results/full-rq1-m1/20261018T003538Z/meta.json` | 1 |
| `results/full-rq1-m2-a3/20261021T072420Z/meta.json` | 1 |
| `results/full-rq1-m2/20261018T103959Z/meta.json` | 1 |
| `results/full-rq1-nofilter/20261014T181702Z/meta.json` | 1 |
| `results/full-rq1-p2-a3/20261021T074955Z/meta.json` | 1 |
| `results/full-rq1-p2/20261018T180435Z/meta.json` | 1 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/meta.json` | 1 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/meta.json` | 1 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/meta.json` | 1 |
| `results/full-rq1-v2-a3/20261021T035350Z/meta.json` | 1 |
| `results/full-rq1-v2-human/20261221T012453Z/meta.json` | 1 |
| `results/full-rq1-v2/20261017T091448Z/meta.json` | 1 |
| `results/full-rq1/20261016T125015Z/meta.json` | 1 |
| `results/full-rq2-a3/20261021T075133Z/meta.json` | 1 |
| `results/full-rq2-null-a3/20261021T093005Z/meta.json` | 1 |
| `results/full-rq2-null/20261017T205121Z/meta.json` | 1 |
| `results/full-rq2-null/20261221T012715Z/meta.json` | 1 |
| `results/full-rq2/20261016T125208Z/meta.json` | 1 |
| `results/full-rq2/20261221T012654Z/meta.json` | 1 |
| `results/pilot-dl19/20261014T022751Z/meta.json` | 1 |
| `results/views/20261014T145047Z/meta.json` | 1 |

### Licence files

- `DATA_LICENSE.md`: the terms for the data in this package, written for this package.
- `LICENSE`: MIT License, copyright 2026 Gokulraj Muthukumar, written for this package.

## Not included

- LLM request cache (holds prompt text) (1): `.cache/`
- MS MARCO passage text (5): `data/processed/trec-dl-2019/passages.tsv`, `data/processed/trec-dl-2019-2020/passages.tsv`, `data/processed/trec-dl-2019-2020/passages_with_pool.tsv`, `data/processed/trec-dl-2019-2020/pool_passages.tsv`, `data/processed/trec-dl-2020/passages.tsv`
- Not in the data allowlist (6): `data/processed/trec-dl-2019-2020/normalized/controls.jsonl`, `data/processed/trec-dl-2019-2020/normalized/manifest.json`, `data/processed/trec-dl-2019-2020/normalized/normalization.jsonl`, `data/processed/trec-dl-2019-2020/normalized/queries.tsv`, `data/processed/trec-dl-2019-2020/normalized/variants_multivalue.jsonl`, `data/runs/.neural_done`
- OS or editor metadata (1)
- Python bytecode (4)
- Raw data (the project's scripts fetch or rebuild it) (1): `data/raw/`
- Virtualenv (1)

## Files

| Path | Bytes | SHA-256 |
|---|---:|---|
| `DATA_LICENSE.md` | 1590 | 396dbf40127bf56215ffd8ace935be2d7e0e10d6879edfe29e1b5c30ff9527e7 |
| `LICENSE` | 1076 | a821b946777569dd3055168ce3a260b5b7c6ca7b4f1a05f6db217e372dc01d3b |
| `Makefile` | 12304 | 9fa6e08656e2e02b35bdc28832a361c3355e286882ec76af14d252f12a940c63 |
| `README.md` | 4908 | 5d959c2b4b13f231febfdf7823cb1cf2ac003f3ae0d4fb848964af5d24212cfe |
| `configs/default.yaml` | 2879 | 2ba6f2fb126015798580632a86c27b017340aa15dfb0087b6e4eaca82a4240f4 |
| `configs/full_rq1_m1.yaml` | 3690 | eb0917c852e750b72d92ea9884a94885cafeb9c345c639d037cbd45304c76758 |
| `configs/full_rq1_m2.yaml` | 4373 | 1626ceccb65ce685398506bd74b1b955d8908772ee859b01c3b1a429a6bb8941 |
| `configs/full_rq1_p2.yaml` | 3731 | f1c3955547d383a3d0037e7074be104a4a3b57badcb774da52b66521c222de74 |
| `configs/full_rq1_v2.yaml` | 6212 | 8a6c1b19233d022860ca9ab94ce6cf7be7b3c5c6df9af43d785e518ba470e742 |
| `configs/full_rq2.yaml` | 2441 | b123784328809201a8415949cc1cf74dd2b6517d024e051e6fb7f6844de2d33c |
| `configs/full_rq2_null.yaml` | 3770 | 42b7e30b9ce4ed4d32689f687a7ea6a37b46bc3d2b4e4011d7c2e2a7a2c01730 |
| `configs/pilot.yaml` | 1823 | 25ab4e7a414e36490cab52df2113656d734582c452b3e9a6171f0307eb179dbb |
| `configs/pilot_llmfilter.yaml` | 1796 | b4191d0c1ee73cf7ff8f5967b15f0b2fe52f96f04bc135c95b8a50d9ffe76a3b |
| `configs/prompts/NOTICE.md` | 1376 | 87b36aecec4f43b5d774b9c8605aff8ac5b39b7976350d3a8c22ca77166b4146 |
| `configs/prompts/simple_relevance_p2.txt` | 265 | a6cd608b2562d08267a57caa836f421b6041fa1626e0880342f53924e784ad86 |
| `configs/prompts/umbrela_dialect_aware.txt` | 1579 | 0104922323e2e5cbed9c7ba9bcbdf6f7019b1acd4ffbe13513c71c35102b75d1 |
| `configs/prompts/umbrela_zeroshot_bing.txt` | 1341 | c92537a4f97293dfe1fd5f3dccc3f7dea44e3ace65061a74dbf8afc833441546 |
| `configs/smoke.yaml` | 1761 | 76055cfa260f3509a8ed07660f157186094583abb1c9f07165ee2738cd178ac0 |
| `configs/views.yaml` | 1544 | 82bff2e5877d99d8b5c304c09efa4c6c796bea6c52e1019c6fdb82d10de46306 |
| `data/README.md` | 2658 | 5e7a9e3a23476343e3d11f2d72b17a01563bbfbe2399ca42d0380a293229f77b |
| `data/processed/trec-dl-2019-2020/audit/LABELLER.md` | 1050 | 27d3da2fea60e197ccd97f9cc63b14ad892e267a5f65d4f7d77251c9ba7c91c8 |
| `data/processed/trec-dl-2019-2020/audit/README.md` | 1335 | b30538e3db4d661690ee337718d26e3e446af370c5e7eec66bce605277078b1d |
| `data/processed/trec-dl-2019-2020/audit/audit.csv` | 5489 | 6315418d55a3fbd90f523b6e9063f0a9a630fade7cf5b0d4c937cf6c571e9e3b |
| `data/processed/trec-dl-2019-2020/audit/audit_key.json` | 5714 | f5fe2ef877d43bff8c86caa22abdc757187362dd43fea3edcd11c83d29eb62da |
| `data/processed/trec-dl-2019-2020/audit/llm_filter.jsonl` | 4391 | 07921b7661f1941912ab760723a3534a84d7d3f6b1c517cab273770b94a5f1f8 |
| `data/processed/trec-dl-2019-2020/controls.jsonl` | 133067 | 52a225b985b1a329bf0a8c58c004c4372585a4bb30ac3e2e94ead0a62bad8501 |
| `data/processed/trec-dl-2019-2020/controls_candidates.jsonl` | 161509 | ea1a99f9a4f194b34b8f63ab0c45f6cda132ad2ff06e8f03f4002c6b64ab980f |
| `data/processed/trec-dl-2019-2020/manifest.json` | 483 | d83137955f6baea17df4aff2e0f91a085921088f9f63448a97f8ed63fea5e219 |
| `data/processed/trec-dl-2019-2020/meaning_check/README.md` | 2782 | 1e0d17b5535e3a9af0d243b4d68b9986436119f630e9b45cb5bef0f651cc64be |
| `data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv` | 77789 | d1e5ca1eb45e3f17b719dcfb3b84f5aacba7008c03911319b0eb54d952093b06 |
| `data/processed/trec-dl-2019-2020/meaning_check/human_labels.csv.ots` | 980 | e03dbe556129e37fdffac71ef090f298b4d2fe978ec7e50b66aefed3ad69071c |
| `data/processed/trec-dl-2019-2020/meaning_check/label_tool.html` | 11130 | cc9aafffb8d781cf27a4e55e98d98ce25f4da39f984bf108dcdd83a600fde635 |
| `data/processed/trec-dl-2019-2020/meaning_check/meaning_check.csv` | 65766 | 65e815ca5c5177a8966ac6ec790a3ac8165abb4f1ef169460398b3506067c854 |
| `data/processed/trec-dl-2019-2020/meaning_check/meaning_check_key.json` | 106558 | e08a7403ee82bd156c33f81e186036b67bf614b1c6c1785e75b9f423ef65bf4c |
| `data/processed/trec-dl-2019-2020/meaning_check/volunteer_100.csv` | 7787 | b59bcf464f92c739f8a62e2d593f83529fcc783d096cbaac9ca5a50785421e59 |
| `data/processed/trec-dl-2019-2020/meaning_check/volunteer_key.json` | 15380 | 8324c221bda5ef60c5c6f34986379988cdeb27b2da644e5b91259551d78500ba |
| `data/processed/trec-dl-2019-2020/pool_passages.json` | 1615 | 658bcfe3c1b43eb47f33ac7c3dff985db76915981fb53b373dc439f5fca12ba4 |
| `data/processed/trec-dl-2019-2020/qrels.txt` | 396449 | 93752ca2efca5262a07ea0e15d0bebcb1eff8919d4ccac1236e95e702caced66 |
| `data/processed/trec-dl-2019-2020/queries.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `data/processed/trec-dl-2019-2020/variants_multivalue.jsonl` | 353840 | a16e2b40cafe18ba7a439438edbbe32d95d94e2f2a7661d0a64c24005ebfd9d6 |
| `data/processed/trec-dl-2019-2020/views/SOURCE.txt` | 32 | f5231455f41edbeffb154475b2eb8ba86710cd813bc767a6b2d4679cd38771ec |
| `data/processed/trec-dl-2019-2020/views/aave.tsv` | 4194 | aa8d402118581c8bac13e20e374ddf46a154dc554684662f437bc9d08cda8304 |
| `data/processed/trec-dl-2019-2020/views/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `data/processed/trec-dl-2019-2020/views/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `data/processed/trec-dl-2019-2020/views/indian.tsv` | 4248 | a5f9e19eaeae83984523996e4185bb806fcb4085844200699a0ce98aee75bc01 |
| `data/processed/trec-dl-2019-2020/views/nigerian.tsv` | 3954 | b831543e896004f41ead21dcc7109003f59de529207d7759be06dde1b69d0c0f |
| `data/processed/trec-dl-2019-2020/views/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `data/processed/trec-dl-2019-2020/views/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `data/processed/trec-dl-2019/manifest.json` | 670 | 7bd3f8fd75f23426e08dc9e407a726e07184d1c7f867971c07c83a4df9973ddd |
| `data/processed/trec-dl-2019/qrels.txt` | 177832 | c5b8c96c38a392da524e364693fd4f8b2e88efa71ee982cff70710f559fe0bf2 |
| `data/processed/trec-dl-2019/queries.tsv` | 1764 | a6779502075f1e8a063e2880fb1c63c026e41a18099bed3f7403526558f96ac9 |
| `data/processed/trec-dl-2019/variants_multivalue.jsonl` | 29164 | 7b6fc1f1212e36ca4051798de946baf7fae28c8247e58050dadee6abad0b29bb |
| `data/processed/trec-dl-2020/manifest.json` | 670 | 07a2da44620e2ac31161580606732d28b8c186d700cf1be692e530d0d1156c28 |
| `data/processed/trec-dl-2020/qrels.txt` | 218617 | ab822f102f8aac9c114f59c7fa8d7a2666813cb27af0fc3dc16444709d0a0aa4 |
| `data/processed/trec-dl-2020/queries.tsv` | 2276 | 5225311298875d7bcdadbd99ae507b805f39d4fd9e8fc8bf145b130bca531766 |
| `data/runs/README.md` | 11934 | da59d4999d52de934523a3ebd5b16e1af30be2e119ee7f60527ac393a93e1aa6 |
| `data/runs/aave/bm25-rm3.run` | 379383 | 5ffc57b931a84864b47fef58e42ad7d1341f8308407b08773af9ea0f3ba6c33b |
| `data/runs/aave/bm25-tuned.run` | 403296 | f734fcc112e159ec6e14d4cbfc45a68d0ee9dbad7108b46113ce8d4ff0b6096a |
| `data/runs/aave/bm25.run` | 344785 | f3707fb02da18e64053f65ed425db7d812bb6d833537be0d102d81018d764448 |
| `data/runs/aave/manifest.json` | 9274 | e87b3730b06d423da3a388485aec675ef7cfc9d8070d8d822d17291279a2cf87 |
| `data/runs/aave/rr-bge-large.run` | 418177 | 01c3a6985c223f88ef70079a751aa889d1978ff4f1dbcef7c3402e728dfa037d |
| `data/runs/aave/rr-bge-reranker-base.run` | 502760 | 1d540caba1c18212bd7618e63ee31983423b8a18eece1869c29f125eeb8813af |
| `data/runs/aave/rr-e5-large.run` | 408477 | d6c6f27ff67b27f666d85e9baf5a59fa124116fce087968f5316d895cf30b7a3 |
| `data/runs/aave/rr-minilm-bi.run` | 418278 | 58e7f85eca56872bfd87ff5dcf12bed0aab36c09fb87d883fdfe496ed916b3a7 |
| `data/runs/aave/rr-minilm-ce.run` | 424596 | 4f854ad4e69c5fcb769646da62b5839bcadaaabea0bbe44126e43d0d0d0b0c41 |
| `data/runs/appalachian/bm25-rm3.run` | 379418 | a7a278f81a57af499544cc926406a5eda9fe5b107019cd601a888120ca4f6b03 |
| `data/runs/appalachian/bm25-tuned.run` | 403428 | e23853bf30495d0a1bde464f57982a6a2fcb8683f7332caf3372b9539348649c |
| `data/runs/appalachian/bm25.run` | 344995 | cb004279286f8ff2f71aa1ce7d95043616bf3b7d2b1a2fedcefc5b525ca67bf7 |
| `data/runs/appalachian/manifest.json` | 9330 | bcd739ea492390de2e953073dcb33fb7be451bc3c9df842219f53408abb4308f |
| `data/runs/appalachian/rr-bge-large.run` | 418177 | e1b0b86656d6bb1c09fce9d8a881d3f33b4b4558f92b901dbde5cc27df0ad734 |
| `data/runs/appalachian/rr-bge-reranker-base.run` | 502716 | 9c05c941840c35bd1e7041046045280df120164f00c651f1b792e9ba6db04117 |
| `data/runs/appalachian/rr-e5-large.run` | 408477 | 67989e915e3e2b26ade84c39492114310fe06f021b4a5e91cf91f78239c62a1d |
| `data/runs/appalachian/rr-minilm-bi.run` | 418272 | a175a0e6d781fc5fd88e4eb5533d3619e2a565ace7c25b55ee4266a6a0725d16 |
| `data/runs/appalachian/rr-minilm-ce.run` | 424506 | 667e685e916ebfa1021ec718a0e5c0d6309ae8289574e4aa534f349b9811e255 |
| `data/runs/chicano/bm25-rm3.run` | 379417 | d2f515a80727afe606200c927406249f3620c8c6766b4bc92adc24763dbc5034 |
| `data/runs/chicano/bm25-tuned.run` | 403413 | 07e6653a13f3fe40844bfbf0196e30e0b47890bf5fc235f4d06ad3b39388b351 |
| `data/runs/chicano/bm25.run` | 344996 | 0f0618e18b1433349496c7143efdcb67f1736641d79855fd6c0ccefb47ce0d78 |
| `data/runs/chicano/manifest.json` | 9298 | 6c79a457d39a471f6e20e78b40a01d49cfe3b3e88029a1e61a7b5e879c0c534d |
| `data/runs/chicano/rr-bge-large.run` | 418179 | 1700a974598d032957f926b9662c3da2fd814cd6b1eee5af9a26bbd5256fc0bf |
| `data/runs/chicano/rr-bge-reranker-base.run` | 502493 | 3bab483927501369c378586ff38d100cad71cf800a70ac3cafdf6ce0f3cfd6b7 |
| `data/runs/chicano/rr-e5-large.run` | 408479 | ad7630286945b60cf409d76500d2f1d0565bbf172e9425e88f22b4e529079c4d |
| `data/runs/chicano/rr-minilm-bi.run` | 418332 | 5717ae932158191010a5d1992d407a4fc25ea754bea706b3ef0276c69efb0c8c |
| `data/runs/chicano/rr-minilm-ce.run` | 424246 | abcff2364456ab6827c0b854f9da530854cdeb90386c67d7491ad36cb21682a6 |
| `data/runs/indian/bm25-rm3.run` | 379386 | e166ca30dfd15fdb68c785fd3ed968c9e4cf129ea664a322d7e3e749f09227ee |
| `data/runs/indian/bm25-tuned.run` | 403471 | e84dcba6c05aee4ea2fa3aa7d3af881fee2bbb15857dd2d67e69aa89c189be6a |
| `data/runs/indian/bm25.run` | 344926 | 4d5f17149da29795fba2a3b4f6310ab48500eddf57019badd6f081b72f655f06 |
| `data/runs/indian/manifest.json` | 9290 | 5ba4467b820d1046970bb4b8ebc28568f381079bc58a04b7c29ea939029921ba |
| `data/runs/indian/rr-bge-large.run` | 418165 | 7e218c7388aa73fef82c404b8d7c4073d82ac47cee2f26bbd1b9d4d9f31402dc |
| `data/runs/indian/rr-bge-reranker-base.run` | 502876 | f1f6ab792fab09e040f05f06d18f5a16a6fcb68c894fce573d637dd68262b361 |
| `data/runs/indian/rr-e5-large.run` | 408465 | 68c21b18ed4297874d7e98fad2a07e62db15926a1a5ca8eca79037a6b9e2eb30 |
| `data/runs/indian/rr-minilm-bi.run` | 418302 | aafc431700f52382c55132c822c7b2c65b05671192bcd912b1d94849b8838f05 |
| `data/runs/indian/rr-minilm-ce.run` | 424802 | ad5e192fe46d760355882d745199984f78bb0ec578ee201039d78b047c74adc2 |
| `data/runs/nigerian/bm25-rm3.run` | 379395 | 6607d58dce75834c9a363ad6f04e0a20e73fd8f9bfd816b90c1c207c3c0b7742 |
| `data/runs/nigerian/bm25-tuned.run` | 403168 | 077b74d82c9058994a15531c52bfe9715fbf8302551e0eed0d9c3ce2e91aed2b |
| `data/runs/nigerian/bm25.run` | 344656 | 28f298bdfe412b45413eb015bebf7f3bfa7917ef6bde0eece5384296c8fbf090 |
| `data/runs/nigerian/manifest.json` | 9306 | 4e981d7a1f911580ff929e643f249363bb34879959ae961b71912f71f631c795 |
| `data/runs/nigerian/rr-bge-large.run` | 418161 | 470379c7a297d960f871464978804b9ac4dee5a966c65c1da257d6810ce833ea |
| `data/runs/nigerian/rr-bge-reranker-base.run` | 502563 | 3d4b7636b6d6be268450e454eccb395fdb7544f5f053a44968feaabe77c59899 |
| `data/runs/nigerian/rr-e5-large.run` | 408461 | 244d826f3d3060502306225b720ea2638d623dab37fd38c1dd384ce7e3b127a2 |
| `data/runs/nigerian/rr-minilm-bi.run` | 418301 | 23fe8d135e16d1e42e439ba0b9f227da2904c5d189e8f1ebd4f0952e0e2bb6d7 |
| `data/runs/nigerian/rr-minilm-ce.run` | 424372 | 54ac25c1d188570bc628f6913e402cbc96de677ab3ea879ccbb010e3ddbed3b1 |
| `data/runs/sae/bm25-rm3.run` | 379416 | 56abbf75172a88c6077b4312a4428f80cecf67d497307c4c5d150e78a0210f17 |
| `data/runs/sae/bm25-tuned.run` | 403418 | e315e9762d1e3ec7faa0ae30401299da0deb29be05c2480a9c44c6c5d6d235e3 |
| `data/runs/sae/bm25.run` | 345014 | e79722194a5cd27185651d8c3588114d542ed29875936c99d83bc3daf9a7bcb7 |
| `data/runs/sae/manifest.json` | 9250 | ea5c1ec5c5b8854476899cdc6dbcae0934c06c2c89a629fed19b4296ac75228d |
| `data/runs/sae/rr-bge-large.run` | 418181 | d045219a391d04eb36be9b68cc29db046912483ff82aa41f4bd4fb48aea707ca |
| `data/runs/sae/rr-bge-reranker-base.run` | 502438 | 82d8c5cb56c30963209c04dc43d03cbb01d1c68e97194ec48572140d8b703045 |
| `data/runs/sae/rr-e5-large.run` | 408481 | ac6f11229f7647e8119ac4ede4dd1573804625c2b0d208521f047946d69d168e |
| `data/runs/sae/rr-minilm-bi.run` | 418328 | 94272bb37624ae7449555269d97db3d1242a76edafb30920314de783d76f44d9 |
| `data/runs/sae/rr-minilm-ce.run` | 424183 | 6d384e301c0e437f8261115e9d3c5165c2aae63c7010fb3a04a1d4512454cddd |
| `data/runs/singapore/bm25-rm3.run` | 379387 | a0a5c0008229efb8945fdccaae476431ac794dace36003f31dd2a0118df757fc |
| `data/runs/singapore/bm25-tuned.run` | 403282 | 9eada09940030e5a4caf209da0d1c2ef85767365bb65f71e4282474fa6407da8 |
| `data/runs/singapore/bm25.run` | 344774 | 2b349b97390724ae08a237658995c1a6060b4c5a97cb7cebf55d33cb4b6816df |
| `data/runs/singapore/manifest.json` | 9314 | f48a4e65777db29be26341366cf8119649300216f4d733b1b951eeb486291cc9 |
| `data/runs/singapore/rr-bge-large.run` | 418173 | 932e332bc63c172799f5acb93aa3706a696590fc17dc2fbdc65f31c4f751fac3 |
| `data/runs/singapore/rr-bge-reranker-base.run` | 502809 | 4b752632b146c6af3866609c2fd8d273c1d422ac283fe51425b918bffb736ef4 |
| `data/runs/singapore/rr-e5-large.run` | 408473 | c89fe5bb2b5466e016f3e5cefc5d05f3fde8f7ef2cd77ac7a12dddfb01f9dd40 |
| `data/runs/singapore/rr-minilm-bi.run` | 418281 | 13eae466bcd0ba6e7526a6ba0d522793f7b4e90f8e8afcff94627de9b8bd644c |
| `data/runs/singapore/rr-minilm-ce.run` | 424487 | 36083b9d6763508970b047911b4062768f2cfc6786a2b5e4975b4b1404e7ce05 |
| `paper/tables/tab_a3_sensitivity.tex` | 6908 | 0d5412acaa060d185190cb9a5bc83e8a86c21c648d162efe345a9063261f8043 |
| `paper/tables/tab_repro_models.tex` | 3494 | 865e44b0918038685c0065b3ef637889254d440c390fbfa49e18fe70eaa42458 |
| `paper/tables/tab_rq1_ablation.tex` | 2770 | 553d4ed1c9282fea1a21dfd6930a1f94a6d037f13afaa4fcee9ff503500ee0ba |
| `paper/tables/tab_rq1_agreement.tex` | 5013 | 0fb251654ee9834130f5e2af8beb805d80a523db1c42453d666aebe8bb719415 |
| `paper/tables/tab_rq1_churn.tex` | 5625 | f74af9d7e8353b285fb8c6cea6ee2fdc4859c2f31c2e0352a2d6cca4225ead62 |
| `paper/tables/tab_rq1_did.tex` | 14685 | 4bcee8cac9f7ab8a5ee2a45224a0c78d7ad9a6916f1feb99ca38c4c3b9da48b3 |
| `paper/tables/tab_rq1_interjudge.tex` | 913 | 2ca80f935876bc9388e0571a59cb60f4c4cdee2a7e38589cc38489dc64d4d106 |
| `paper/tables/tab_rq1_null.tex` | 3131 | 36f9d01c01233036faedb8449dccdc1dec773da3ffd761d30732871eb18f6f0b |
| `paper/tables/tab_rq1_robustness.tex` | 2487 | 9cc342d1bcd75ffc3896ac6106eb34edf2be62c7e5b20321100d837bc3cd7770 |
| `paper/tables/tab_rq1_secondary.tex` | 15120 | 067fc69b1761580451790b6fcbb1615f36b4d6a508bdcd0bf82aadbed9cd7721 |
| `paper/tables/tab_rq1_shift.tex` | 8801 | d18d2d0a39630b398a0b8a15884cb1468557b3c13280f21472edcfb2692d7cc5 |
| `requirements.txt` | 872 | 7c5220c1928e5c726f5f6c3ebbf1358ac9ea3f4d2a5c89a26e5d58da0d158427 |
| `results/a3-sensitivity/20261221T012838Z/a3_sensitivity.csv` | 282302 | 575ed8c6cd5c4e48b0fc05bf12519701c3f86f5f1ddeef20ed611ca8e810c310 |
| `results/a3-sensitivity/20261221T012838Z/a3_summary.csv` | 2815 | 47e9ef64cc95a1f688500ef085443006264eadff011f9508072f2496776566fe |
| `results/a3-sensitivity/20261221T012838Z/config.yaml` | 1107 | 42eaac1c98110498ce72a2e1d8e26576dc5d4469a4aa050c8d5f8e2561033003 |
| `results/a3-sensitivity/20261221T012838Z/cutoff_accounting.csv` | 13101 | a3f4f6b8808ef4155469ea1eb40553a6a908ef632e45bd693cf5acc2d97e346b |
| `results/a3-sensitivity/20261221T012838Z/meta.json` | 1100 | 25df09e74b34874aeb6128f915f191a6cb59f73b2030093128768ffa656b6825 |
| `results/a3-sensitivity/20261221T012838Z/summary.md` | 11437 | de5a0b441eccd6f4a6fd39e91bb8b852641dda973cec1b3bfbebffc36474f005 |
| `results/a3-sensitivity/20261221T012838Z/tab_a3_sensitivity.tex` | 6908 | 0d5412acaa060d185190cb9a5bc83e8a86c21c648d162efe345a9063261f8043 |
| `results/audit-score/20261014T215838Z/LABELLER.md` | 1050 | 27d3da2fea60e197ccd97f9cc63b14ad892e267a5f65d4f7d77251c9ba7c91c8 |
| `results/audit-score/20261014T215838Z/SHA256SUMS` | 579 | a720764c93fc8558d429452789e8f41b0e474859dfeaf6d44b6e6a13b27c94c5 |
| `results/audit-score/20261014T215838Z/audit.csv` | 5489 | 6315418d55a3fbd90f523b6e9063f0a9a630fade7cf5b0d4c937cf6c571e9e3b |
| `results/audit-score/20261014T215838Z/audit_key.json` | 5714 | f5fe2ef877d43bff8c86caa22abdc757187362dd43fea3edcd11c83d29eb62da |
| `results/audit-score/20261014T215838Z/llm_filter.jsonl` | 4391 | 07921b7661f1941912ab760723a3534a84d7d3f6b1c517cab273770b94a5f1f8 |
| `results/audit-score/20261014T215838Z/score.txt` | 218 | 58066413080e49786068c59d704474d284f847070b2e8bd00a08ec1ea37fd287 |
| `results/full-rq1-m1-a3/20261021T062127Z/config.yaml` | 1812 | 7b517062d526b20512a115715d07acf4651b854c5afa00a060a72e331f57fed9 |
| `results/full-rq1-m1-a3/20261021T062127Z/judge_stats.csv` | 244 | 1a001e241267ed17def2f75640afffd5747bc38f09bc64ce717b0d2c3ea70735 |
| `results/full-rq1-m1-a3/20261021T062127Z/judgments.jsonl` | 4627777 | 366af67df56f4f6584f0bc55124e2588097616ae36db9b8c486042211ac113ad |
| `results/full-rq1-m1-a3/20261021T062127Z/meta.json` | 348 | e630d073e27cc23502589989c2a8f85a38886b9a739179141dac2357db7f7729 |
| `results/full-rq1-m1-a3/20261021T062127Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-m1-a3/20261021T062127Z/parse_paths.csv` | 1054 | b9e81b5ff1c50d912c91e00385b54b2e8fdcb0112b86b9c84314ad2b9b7558d6 |
| `results/full-rq1-m1-a3/20261021T062127Z/rq1_agreement.csv` | 4462 | 14e82656ed9031731fc868340d44b0ae8a5fa03577319fcb7632c9135c87be31 |
| `results/full-rq1-m1-a3/20261021T062127Z/rq1_did.csv` | 4058 | 3bc08225b8e8954b1619cfd103a4ca80f56e98f62fc420be16822b9f7bdf82db |
| `results/full-rq1-m1-a3/20261021T062127Z/rq1_did_bounds.csv` | 5583 | 509a29f337e5cce7082762fdd1f17257767414e865a94e6578b28f47c12bdc6b |
| `results/full-rq1-m1-a3/20261021T062127Z/rq1_judge_agreement.csv` | 615 | 443c83447427d84ea0610c3964c47217142b12c1c7377fb2fbb8673b98bb99b4 |
| `results/full-rq1-m1-a3/20261021T062127Z/rq1_shift.csv` | 8924 | 83811ff253271c367667bda7ee8a0a1eb73fe25d17f6737c98648fe4dc463e7e |
| `results/full-rq1-m1-a3/20261021T062127Z/summary.json` | 2400 | bdff901b8a397d98b4e3e9f28d4e83955f25d52b204af9ce7022ad01815b5aea |
| `results/full-rq1-m1-a3/20261021T062127Z/summary.md` | 8498 | a70a44168252014c99f5bba2a83ff71716a12594579de1c5e98092a3a311e56e |
| `results/full-rq1-m1-a3/20261021T062127Z/variant_counts.csv` | 471 | 5c0f003255899e781e5796cc543d96bbb96e52377fa1206ce1ac14c437282ee4 |
| `results/full-rq1-m1-a3/20261021T062127Z/variants.jsonl` | 259630 | ec22f6432348d62ee59ba30f3731aa4ffc1b16c0fecb152f2099cab0f9bd34ee |
| `results/full-rq1-m1-a3/20261021T062127Z/variants/aave.tsv` | 4194 | aa8d402118581c8bac13e20e374ddf46a154dc554684662f437bc9d08cda8304 |
| `results/full-rq1-m1-a3/20261021T062127Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq1-m1-a3/20261021T062127Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq1-m1-a3/20261021T062127Z/variants/indian.tsv` | 4248 | a5f9e19eaeae83984523996e4185bb806fcb4085844200699a0ce98aee75bc01 |
| `results/full-rq1-m1-a3/20261021T062127Z/variants/nigerian.tsv` | 3954 | b831543e896004f41ead21dcc7109003f59de529207d7759be06dde1b69d0c0f |
| `results/full-rq1-m1-a3/20261021T062127Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1-m1-a3/20261021T062127Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq1-m1/20261018T003538Z/config.yaml` | 1789 | 472de61d929c717113fc90dfc44e96ad818428c4a1ce2c513377d8132a27dc5b |
| `results/full-rq1-m1/20261018T003538Z/judge_stats.csv` | 249 | b17f1557974b91ab336979957bc1c1f5710462e67b2b56064b0af424bf46364a |
| `results/full-rq1-m1/20261018T003538Z/judgments.jsonl` | 4918762 | 21035d822a69123300e79de1ab1f243a0fce24205951d7bb01c0820bc477f63a |
| `results/full-rq1-m1/20261018T003538Z/meta.json` | 291 | c76ec6281e5be2e9229497e62796c21bfc7fd31c0dcc7bcdb71c61cf51f8c741 |
| `results/full-rq1-m1/20261018T003538Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-m1/20261018T003538Z/parse_paths.csv` | 1607 | bed925b13911b92b9b8321c0bdd4f9eeb9305a17039c9ca3041ef0a23ef9a9f0 |
| `results/full-rq1-m1/20261018T003538Z/rq1_agreement.csv` | 4507 | e6252ac2b2216b58b5f76a00fdf2aa0fb5a016d24862824e05e13e12d25a485d |
| `results/full-rq1-m1/20261018T003538Z/rq1_did.csv` | 4095 | 00bf1d85e7562bdc30594e4852ce8ef6e4ce8d7fc8097612c8f7c942be871b6c |
| `results/full-rq1-m1/20261018T003538Z/rq1_did_bounds.csv` | 5647 | fcb87704d33db8a18592c1cd372f2d7695ee973d9583d0a6a27da1daad9ec009 |
| `results/full-rq1-m1/20261018T003538Z/rq1_judge_agreement.csv` | 617 | 43c1c98299e311ae84584309c648f679ccd3e03b38898e686ca79db0d93e977c |
| `results/full-rq1-m1/20261018T003538Z/rq1_shift.csv` | 9077 | 73d6f31ca825431e068625ef20d1337a7c03d26892991c480102b7d2a649b95e |
| `results/full-rq1-m1/20261018T003538Z/summary.json` | 2430 | d3cdbe5267f9766ed8316338f579f298f0fd7256e0c67d32b2c079bee53ee86f |
| `results/full-rq1-m1/20261018T003538Z/summary.md` | 8502 | 99a77c25f37afda038b481cf061676a4d15c1028e0df571ba1953ff9d8b84b7b |
| `results/full-rq1-m1/20261018T003538Z/variant_counts.csv` | 471 | 5c0f003255899e781e5796cc543d96bbb96e52377fa1206ce1ac14c437282ee4 |
| `results/full-rq1-m1/20261018T003538Z/variants.jsonl` | 259630 | ec22f6432348d62ee59ba30f3731aa4ffc1b16c0fecb152f2099cab0f9bd34ee |
| `results/full-rq1-m1/20261018T003538Z/variants/aave.tsv` | 4194 | aa8d402118581c8bac13e20e374ddf46a154dc554684662f437bc9d08cda8304 |
| `results/full-rq1-m1/20261018T003538Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq1-m1/20261018T003538Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq1-m1/20261018T003538Z/variants/indian.tsv` | 4248 | a5f9e19eaeae83984523996e4185bb806fcb4085844200699a0ce98aee75bc01 |
| `results/full-rq1-m1/20261018T003538Z/variants/nigerian.tsv` | 3954 | b831543e896004f41ead21dcc7109003f59de529207d7759be06dde1b69d0c0f |
| `results/full-rq1-m1/20261018T003538Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1-m1/20261018T003538Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq1-m2-a3/20261021T072420Z/config.yaml` | 1911 | 6ad662fcd8221b7c678c249cd615492989df8b462e7dab4629308de5bc28c794 |
| `results/full-rq1-m2-a3/20261021T072420Z/judge_stats.csv` | 244 | cb489abb9ff1d5e307cf6715e04593588f38941fb73d717aab9f29c8d913253a |
| `results/full-rq1-m2-a3/20261021T072420Z/judgments.jsonl` | 4573907 | a9c88f067471b861e86405093d0ed40250fc80e94f1c1674cb5eee0c31ab04f9 |
| `results/full-rq1-m2-a3/20261021T072420Z/meta.json` | 348 | afdddcf1588e6c5fa3497129a6075fda211307afda523093a204c629c5016569 |
| `results/full-rq1-m2-a3/20261021T072420Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-m2-a3/20261021T072420Z/parse_paths.csv` | 1054 | b9e81b5ff1c50d912c91e00385b54b2e8fdcb0112b86b9c84314ad2b9b7558d6 |
| `results/full-rq1-m2-a3/20261021T072420Z/rq1_agreement.csv` | 4537 | 351a329fad02e5e6fa655b8da99032ff41600d1146385a6e2e4cbf249b933b5d |
| `results/full-rq1-m2-a3/20261021T072420Z/rq1_did.csv` | 3926 | 01e4b4d9d30f96ae80dc89cf4c30e343d7a7138b463df362dea4e7f7e453a92c |
| `results/full-rq1-m2-a3/20261021T072420Z/rq1_did_bounds.csv` | 5455 | 58151b3c478747b2de606b1818adff47e054ffb1261a50499ce28da30ed85794 |
| `results/full-rq1-m2-a3/20261021T072420Z/rq1_judge_agreement.csv` | 611 | 6e907890244b32d1853e6225c0c226d11e285ab750e7dd908fcd222c2e786261 |
| `results/full-rq1-m2-a3/20261021T072420Z/rq1_shift.csv` | 8710 | fe9886a8f034d1c37478349acedd2bb433fb17c6217fdb52d2ce09e99b6529fa |
| `results/full-rq1-m2-a3/20261021T072420Z/summary.json` | 2407 | 0f347ff99f585318fa069875200e82f89002b9863aa55518a0acf28f9b3901ad |
| `results/full-rq1-m2-a3/20261021T072420Z/summary.md` | 8508 | c5fad9c3e138b0e401a8bc94adf269d52fabbbda972b166e8db58a193e1b1942 |
| `results/full-rq1-m2-a3/20261021T072420Z/variant_counts.csv` | 471 | e1903b264c812af849cf741baf7d0213d852d52f8d1f86dd9bc7a722cc979326 |
| `results/full-rq1-m2-a3/20261021T072420Z/variants.jsonl` | 260799 | b8036351e9abbf4936eaf626d4c9c9b0a157e5cbb2ad1406b07e659cbe5b5378 |
| `results/full-rq1-m2-a3/20261021T072420Z/variants/aave.tsv` | 4315 | be842b978b15237ce7d8986f1ed87a02f1daf29fa87cc819a5f6a4e716a6057b |
| `results/full-rq1-m2-a3/20261021T072420Z/variants/appalachian.tsv` | 4327 | cdb401b88321b9748d7c78a428ae7cd9c9f84b3858df914044e7e706dd521ad9 |
| `results/full-rq1-m2-a3/20261021T072420Z/variants/chicano.tsv` | 4285 | 99e658e9bb238b733bf6026383a8458807580a22be1bcd674bf8d4a5fb69057e |
| `results/full-rq1-m2-a3/20261021T072420Z/variants/indian.tsv` | 4301 | f29ce8e56f110a27bb66c639d361039bd8996064c386c30cc43be585bffdaa3f |
| `results/full-rq1-m2-a3/20261021T072420Z/variants/nigerian.tsv` | 4311 | a3915e3d746c1291e12b9c51ac8d74e00b76b41f1f5fe62fdc7fb47acb759769 |
| `results/full-rq1-m2-a3/20261021T072420Z/variants/sae.tsv` | 4280 | 71e1ad8586703911f33e7a07713202e6a5d6b06c595da42df2c8178212a4b4a7 |
| `results/full-rq1-m2-a3/20261021T072420Z/variants/singapore.tsv` | 4210 | 8aa337ba7fc8a89bf0058ccdaf30e42bd08f01b327050e114b3c1ad645e2cdd0 |
| `results/full-rq1-m2/20261018T103959Z/config.yaml` | 1888 | 92d7168b7fe562d88189a98208a9551e4c2d82129263e950ca20be69ec47b360 |
| `results/full-rq1-m2/20261018T103959Z/judge_stats.csv` | 249 | b79167e8faab2d0cc49d6a85511e96300e819268aa5245a95ab5d8ed8f80eada |
| `results/full-rq1-m2/20261018T103959Z/judgments.jsonl` | 4588780 | f3b52074fbeeb52aa1118e37f3fb541d71ab2289e7344a4f807267d5ad22d9e9 |
| `results/full-rq1-m2/20261018T103959Z/meta.json` | 291 | 339834225a660c946b114c53104a09dd1d67ef47702e7ed22849863c25eb1344 |
| `results/full-rq1-m2/20261018T103959Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-m2/20261018T103959Z/parse_paths.csv` | 1604 | 0439be32b043890e5cfaf261eb6109cea5c2f9d549bb19b76fb76c203725388e |
| `results/full-rq1-m2/20261018T103959Z/rq1_agreement.csv` | 4511 | 98edf55759c695b25aa3aa0e64bca177d9bb9b3ee5b9ddbacd92984f3e8f4f0f |
| `results/full-rq1-m2/20261018T103959Z/rq1_did.csv` | 3967 | 026a1dc65d1db914451a8e1f2b57e1db58e96ed1a21ce720c37e2679c322900a |
| `results/full-rq1-m2/20261018T103959Z/rq1_did_bounds.csv` | 5383 | 8e46d9e1df76e7f42f2c9e76aebec36b5754711bdb9433946941d076798a6f69 |
| `results/full-rq1-m2/20261018T103959Z/rq1_judge_agreement.csv` | 613 | 6d7e982bc8e0a95506b7e4256c5ff2728e536d2fe98fb81a8d5875e0433dffd9 |
| `results/full-rq1-m2/20261018T103959Z/rq1_shift.csv` | 8646 | ac17269ac3fd655ef2e390ed070679cb3d0b29b6e78847b97d25c58175308a31 |
| `results/full-rq1-m2/20261018T103959Z/summary.json` | 2432 | 18bc42fe1231c85db05a9f32cfd0ef17a50b24f1980409d3f1b09a2ffc06937f |
| `results/full-rq1-m2/20261018T103959Z/summary.md` | 8512 | 6c2fa4e4e33c7d7122528a6963428efc4f26fca84ce719c2a7e9aa7f570806d1 |
| `results/full-rq1-m2/20261018T103959Z/variant_counts.csv` | 471 | e1903b264c812af849cf741baf7d0213d852d52f8d1f86dd9bc7a722cc979326 |
| `results/full-rq1-m2/20261018T103959Z/variants.jsonl` | 260799 | b8036351e9abbf4936eaf626d4c9c9b0a157e5cbb2ad1406b07e659cbe5b5378 |
| `results/full-rq1-m2/20261018T103959Z/variants/aave.tsv` | 4315 | be842b978b15237ce7d8986f1ed87a02f1daf29fa87cc819a5f6a4e716a6057b |
| `results/full-rq1-m2/20261018T103959Z/variants/appalachian.tsv` | 4327 | cdb401b88321b9748d7c78a428ae7cd9c9f84b3858df914044e7e706dd521ad9 |
| `results/full-rq1-m2/20261018T103959Z/variants/chicano.tsv` | 4285 | 99e658e9bb238b733bf6026383a8458807580a22be1bcd674bf8d4a5fb69057e |
| `results/full-rq1-m2/20261018T103959Z/variants/indian.tsv` | 4301 | f29ce8e56f110a27bb66c639d361039bd8996064c386c30cc43be585bffdaa3f |
| `results/full-rq1-m2/20261018T103959Z/variants/nigerian.tsv` | 4311 | a3915e3d746c1291e12b9c51ac8d74e00b76b41f1f5fe62fdc7fb47acb759769 |
| `results/full-rq1-m2/20261018T103959Z/variants/sae.tsv` | 4280 | 71e1ad8586703911f33e7a07713202e6a5d6b06c595da42df2c8178212a4b4a7 |
| `results/full-rq1-m2/20261018T103959Z/variants/singapore.tsv` | 4210 | 8aa337ba7fc8a89bf0058ccdaf30e42bd08f01b327050e114b3c1ad645e2cdd0 |
| `results/full-rq1-nofilter/20261014T181702Z/config.yaml` | 1928 | 573ee85d4acdf56e80c3cdfb0677eb59b46f46f21efb3b5b81726bad384d5b9a |
| `results/full-rq1-nofilter/20261014T181702Z/judge_stats.csv` | 411 | 76486040819ba208bbdc3968d01acb5931456dd15288dd5dc2903de1f02680a0 |
| `results/full-rq1-nofilter/20261014T181702Z/judgments.jsonl` | 16686052 | 07007770b9a4136b351bad9d74a25738f8e615201a8b8a9c09e99a125d651f4d |
| `results/full-rq1-nofilter/20261014T181702Z/meta.json` | 341 | f6060f3b14c544a0ea12fd322f525b2056d50d52c51ca53772897ea62aedc6f0 |
| `results/full-rq1-nofilter/20261014T181702Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-nofilter/20261014T181702Z/rq1_agreement.csv` | 15626 | 080200e7000e2adf33bb0dd3bbe4af3cd7e094dcc814b72c299b050f15ee965d |
| `results/full-rq1-nofilter/20261014T181702Z/rq1_judge_agreement.csv` | 908 | f0a6e1f94ada026e0dd4ef7cbee2fb6346d3f63291323f8ea92cb8dcf234274d |
| `results/full-rq1-nofilter/20261014T181702Z/rq1_shift.csv` | 29489 | 9dcc04f27f1361798095c8f260f46be5fd0e76c7d097a0dfd5154108d1782836 |
| `results/full-rq1-nofilter/20261014T181702Z/summary.json` | 3458 | 4a327f00c7eb29cad86dcaab61afd8fb40e0c4f0bbbdbc12a08ce65744692fdb |
| `results/full-rq1-nofilter/20261014T181702Z/summary.md` | 14117 | 8c8a893c8f84bd453b68dc8a95f33ed54dd42415401a162d37fca15a9a9271f4 |
| `results/full-rq1-nofilter/20261014T181702Z/variant_counts.csv` | 704 | 1d96768338d14a1021ca4cf198499c8d5a5de792e9999b28d26be296d5b91214 |
| `results/full-rq1-nofilter/20261014T181702Z/variants.jsonl` | 355987 | 5a5d8e2616c32428578d748af305afaad93b927736892fe37d8eb49314ef5793 |
| `results/full-rq1-nofilter/20261014T181702Z/variants/aave.tsv` | 4194 | aa8d402118581c8bac13e20e374ddf46a154dc554684662f437bc9d08cda8304 |
| `results/full-rq1-nofilter/20261014T181702Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq1-nofilter/20261014T181702Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq1-nofilter/20261014T181702Z/variants/indian.tsv` | 4248 | a5f9e19eaeae83984523996e4185bb806fcb4085844200699a0ce98aee75bc01 |
| `results/full-rq1-nofilter/20261014T181702Z/variants/nigerian.tsv` | 3954 | b831543e896004f41ead21dcc7109003f59de529207d7759be06dde1b69d0c0f |
| `results/full-rq1-nofilter/20261014T181702Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1-nofilter/20261014T181702Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq1-p2-a3/20261021T074955Z/config.yaml` | 1821 | ec8fc5d8fcd9a7d04f6f40fe8e793be9ec694c696aeac8d2ce24fddcd62a9f30 |
| `results/full-rq1-p2-a3/20261021T074955Z/judge_stats.csv` | 241 | 38ad0e5b471c58dce23a72741385741f854ecd9f6995c576481b9b59be5a569e |
| `results/full-rq1-p2-a3/20261021T074955Z/judgments.jsonl` | 10331098 | 0815c91522e437c8ce4a530d6f7f1ac6f343be1d958ed2312e7593af14c387ea |
| `results/full-rq1-p2-a3/20261021T074955Z/meta.json` | 348 | 965850cc7673b76ec6b5e8fa1ffd6bdf6a5928f337abf179a8f3ab487bbe0df7 |
| `results/full-rq1-p2-a3/20261021T074955Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-p2-a3/20261021T074955Z/parse_paths.csv` | 3135 | f7c3f5d4f58b4b2e848ddbc37ebf9ebe17a2b9e09344db206cf422c30d995c55 |
| `results/full-rq1-p2-a3/20261021T074955Z/rq1_agreement.csv` | 4867 | 28b4f632e8208a529b125f0a8206b6d9feb426f04964c79ec5699d747aa6dc9a |
| `results/full-rq1-p2-a3/20261021T074955Z/rq1_did.csv` | 4073 | 219daa50d4ff5103c54814a88a5a7c603249e528480a6c83e2574cabd632abb7 |
| `results/full-rq1-p2-a3/20261021T074955Z/rq1_did_bounds.csv` | 5531 | c2399f83544e1f201f8d1aeb5ba65fd4e560e020cf25507c98d8bae60d7c6a7e |
| `results/full-rq1-p2-a3/20261021T074955Z/rq1_judge_agreement.csv` | 659 | 0edc3a064bfbd3076143f6b4f820bb1d5010d920048fd9f2a28302a85a4d3717 |
| `results/full-rq1-p2-a3/20261021T074955Z/rq1_null.csv` | 558 | 66f4324cd9ec34e503f46e3ddf087a2a6565dfde801d8fb56c06bf41b356c53b |
| `results/full-rq1-p2-a3/20261021T074955Z/rq1_shift.csv` | 9922 | 9d8af27f8591b05bcdeb7203851ec3d63c0db19fa36e1b387191d13e3e737f1e |
| `results/full-rq1-p2-a3/20261021T074955Z/summary.json` | 2506 | 47e3579acb33fe0864b1eaaac45a4a8b7f91dd8f7264b7b7930e97366f83c0aa |
| `results/full-rq1-p2-a3/20261021T074955Z/summary.md` | 9225 | c433c8f3d11fb6398f8d6782fd61c8b2b269102458fd9a0e3a72cb6d53e217b3 |
| `results/full-rq1-p2-a3/20261021T074955Z/variant_counts.csv` | 497 | 02a234df967dfb678cafaf65811eee72b12e130666b4ef7efd599fcfdd506e33 |
| `results/full-rq1-p2-a3/20261021T074955Z/variants.jsonl` | 277978 | 110b844427f5e8f7e4358627c9ff08e4dc1c48269ac92864e1a9bc842b79ca6e |
| `results/full-rq1-p2-a3/20261021T074955Z/variants/aave.tsv` | 4194 | aa8d402118581c8bac13e20e374ddf46a154dc554684662f437bc9d08cda8304 |
| `results/full-rq1-p2-a3/20261021T074955Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq1-p2-a3/20261021T074955Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq1-p2-a3/20261021T074955Z/variants/indian.tsv` | 4248 | a5f9e19eaeae83984523996e4185bb806fcb4085844200699a0ce98aee75bc01 |
| `results/full-rq1-p2-a3/20261021T074955Z/variants/nigerian.tsv` | 3954 | b831543e896004f41ead21dcc7109003f59de529207d7759be06dde1b69d0c0f |
| `results/full-rq1-p2-a3/20261021T074955Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1-p2-a3/20261021T074955Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq1-p2/20261018T180435Z/config.yaml` | 1798 | dc5c401d9140781bfdf61fbf7cec938b1d66fbb0aa313f5850a373335a378971 |
| `results/full-rq1-p2/20261018T180435Z/judge_stats.csv` | 250 | 3de8c660792c17f0774f424eaea5296c8adef2bc6617f712ab8be39ae6e4ce73 |
| `results/full-rq1-p2/20261018T180435Z/judgments.jsonl` | 9886267 | ceed78fc6be99b177002388207820fe966f2eafe0792e982e173be08556b5316 |
| `results/full-rq1-p2/20261018T180435Z/meta.json` | 291 | ba32a5c657a89f2342dbc71afadbc85b0a1aa17003c3b621e7ce5055312ca62e |
| `results/full-rq1-p2/20261018T180435Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-p2/20261018T180435Z/parse_paths.csv` | 3123 | 0f268fa49631d8faf00639dbab91003588c63d6bb390019a8a4dc7e849d7ed9d |
| `results/full-rq1-p2/20261018T180435Z/rq1_agreement.csv` | 4867 | 28b4f632e8208a529b125f0a8206b6d9feb426f04964c79ec5699d747aa6dc9a |
| `results/full-rq1-p2/20261018T180435Z/rq1_did.csv` | 4073 | 219daa50d4ff5103c54814a88a5a7c603249e528480a6c83e2574cabd632abb7 |
| `results/full-rq1-p2/20261018T180435Z/rq1_did_bounds.csv` | 5531 | c2399f83544e1f201f8d1aeb5ba65fd4e560e020cf25507c98d8bae60d7c6a7e |
| `results/full-rq1-p2/20261018T180435Z/rq1_judge_agreement.csv` | 659 | 0edc3a064bfbd3076143f6b4f820bb1d5010d920048fd9f2a28302a85a4d3717 |
| `results/full-rq1-p2/20261018T180435Z/rq1_null.csv` | 558 | 66f4324cd9ec34e503f46e3ddf087a2a6565dfde801d8fb56c06bf41b356c53b |
| `results/full-rq1-p2/20261018T180435Z/rq1_shift.csv` | 9922 | 9d8af27f8591b05bcdeb7203851ec3d63c0db19fa36e1b387191d13e3e737f1e |
| `results/full-rq1-p2/20261018T180435Z/summary.json` | 2509 | e5adddfa577bda29220a9f9f0cb5635ac40c57de9cec4b43e2ad6050525538e0 |
| `results/full-rq1-p2/20261018T180435Z/summary.md` | 9227 | 0f461cb19ba559d0ab1883beefcd5165b72bbb4c5dd12b987bfb3f180768321f |
| `results/full-rq1-p2/20261018T180435Z/variant_counts.csv` | 497 | 02a234df967dfb678cafaf65811eee72b12e130666b4ef7efd599fcfdd506e33 |
| `results/full-rq1-p2/20261018T180435Z/variants.jsonl` | 277978 | 110b844427f5e8f7e4358627c9ff08e4dc1c48269ac92864e1a9bc842b79ca6e |
| `results/full-rq1-p2/20261018T180435Z/variants/aave.tsv` | 4194 | aa8d402118581c8bac13e20e374ddf46a154dc554684662f437bc9d08cda8304 |
| `results/full-rq1-p2/20261018T180435Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq1-p2/20261018T180435Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq1-p2/20261018T180435Z/variants/indian.tsv` | 4248 | a5f9e19eaeae83984523996e4185bb806fcb4085844200699a0ce98aee75bc01 |
| `results/full-rq1-p2/20261018T180435Z/variants/nigerian.tsv` | 3954 | b831543e896004f41ead21dcc7109003f59de529207d7759be06dde1b69d0c0f |
| `results/full-rq1-p2/20261018T180435Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1-p2/20261018T180435Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq1-v2-a3-human/20261221T012413Z/config.yaml` | 2579 | 592afe46053150b4da1a6ad096de57dac1a774988c5bfdaf7fa8246d86d9d90a |
| `results/full-rq1-v2-a3-human/20261221T012413Z/judge_stats.csv` | 453 | fa34b2d0f1b330cdac2676cc13d5b69889b4764d3843abd749851118b72234e3 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/judgments.jsonl` | 23166690 | e950f5bfdefec47ff8f2666079117524ba9fcfbe4e47cd5e80c9324501b08498 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/meta.json` | 463 | 24ac16a1271f65b9847e74895a000ffa53ac0fd8c6992309b75535f660bf5775 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/parse_paths.csv` | 7793 | 14223abfa527ef9f08c7898294ccba215bec2a0964b0d646d15edb439c739d6f |
| `results/full-rq1-v2-a3-human/20261221T012413Z/rq1_agreement.csv` | 30192 | 0c1df2981788fc8cb15d6b0c7607366e364454b89444aea6ec78d6b98e42ad66 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/rq1_did.csv` | 14428 | 25835770fe333192c72f2643a73786d3b71adcf8a97d6205d3a32b1a11288e06 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/rq1_did_bounds.csv` | 21453 | 1b67da33e05d0209f49dfbc277596746f60e75b957c57041ff8742a7e610023f |
| `results/full-rq1-v2-a3-human/20261221T012413Z/rq1_judge_agreement.csv` | 1231 | 0c250ebb015be398dd094ee71cde0007173deec523c75898d8f9a76d4f61bba6 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/rq1_null.csv` | 1681 | 05aa53ccfecb5d1a89523dcc41879c0fcc5753aed10a3c2546f9a4e4d758892f |
| `results/full-rq1-v2-a3-human/20261221T012413Z/rq1_shift.csv` | 59869 | d675f94d980d7de2666ec9d779dd77806d018d6a2b73350165e3465f2044ef31 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/summary.json` | 6196 | 8ab186fabb54f67f0c572b664db142fa383d5b45dce1c62d2971a33cae2a5ea3 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/summary.md` | 35133 | 7edde56f710d754cdfaff7962638b7108e575f29171387734b9e2e6812b55df8 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/variant_counts.csv` | 941 | 87e6418bd69e044627b71dfbc942f41ffc5dff8c67e944128b3dcb4f5c14e2f3 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/variants.jsonl` | 487434 | 8f894d35d5a6282e2a9e5acbebc9f84d918504a1779171cd94aa8fb274125c69 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/variants/aave.tsv` | 4194 | aa8d402118581c8bac13e20e374ddf46a154dc554684662f437bc9d08cda8304 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/variants/indian.tsv` | 4248 | a5f9e19eaeae83984523996e4185bb806fcb4085844200699a0ce98aee75bc01 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/variants/nigerian.tsv` | 3954 | b831543e896004f41ead21dcc7109003f59de529207d7759be06dde1b69d0c0f |
| `results/full-rq1-v2-a3-human/20261221T012413Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1-v2-a3-human/20261221T012413Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/config.yaml` | 2525 | ef1feda4b0904abac5eb1f119535e7d7cfdd3ed9e208714a48574a351c73cd29 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/judge_stats.csv` | 454 | f0a9e0a39f49a2b81c87bfa33f625624008d22d9f71c41099a982d44594511fe |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/judgments.jsonl` | 23020542 | 9aad168d4794aa3d59c788def29821fef44e082cfe605cb92bc44fba985d61a9 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/meta.json` | 438 | 69a940a3c8387026ee85eb8d88f29a2b2d2360bbc44e1f175288bd9e3a959d7b |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/parse_paths.csv` | 7793 | 0cc2a6b847039e92f49aea7ccd2a54f49503320e14e4eca6f2d49dcf04a8622c |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/rq1_agreement.csv` | 30075 | 0a24cbcf8cd93513594a5340eadc916b753b62db7c9036ad84cf3cb58205b4d1 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/rq1_did.csv` | 14203 | 2314ea1df7d3fddbf5dffd44c82b7402116b18df72c357c9982b6d3f5a9e1a4e |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/rq1_did_bounds.csv` | 20841 | cff6a5dfe4e700852c1b204b8d40bc113e8e34a672201d31ce935f1a70093f83 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/rq1_judge_agreement.csv` | 1232 | f63953de08caba07ae9e59a4dd2e9535a9fc4ac58089554f44a82114535f79d5 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/rq1_null.csv` | 1681 | 05aa53ccfecb5d1a89523dcc41879c0fcc5753aed10a3c2546f9a4e4d758892f |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/rq1_shift.csv` | 61387 | c2a1da0f91d94f1995ba117bf7aaa50c4086f4cb3dae507ea49d89ebe7ebc93e |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/summary.json` | 6024 | 1cb3cb56f990ab6f2dcb7cf8dc2c1d2f5786d6599e8ca476f47876af07dbd995 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/summary.md` | 35119 | 2758444b64dcff748f3ced70c2757d060bf95158812d961e7c88e5e9ee9b8ef5 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/variant_counts.csv` | 941 | 67ff06f6262eee8423e788d2298237924c893128758227deaac936bc2af67b39 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/variants.jsonl` | 498880 | 5161b3b167fbf2d43cab797306030c2f24c55ed2d03d254dad25450d7f8ce521 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/variants/aave.tsv` | 4142 | b786d4730d1420c89eee1fe772c1a12ae29912ce86e99c1b2cd0fb221910035b |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/variants/appalachian.tsv` | 4187 | 08c8f9c7f11969614623cbae6cd6358225dff6cd2ee6090e0f9bac7db353b48f |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/variants/chicano.tsv` | 4025 | 9a57eac1533ddf80ec1dd717c17a92a4cd1fb5384daaba7bd0c9b8e6eb346e46 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/variants/indian.tsv` | 4102 | cf8530376cf332c22d524cfa97f84e6f3dd3b598f52f5fe67de847ad0fdfcf82 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/variants/nigerian.tsv` | 3773 | e241270ee41529a57a4aae1ca6ffda980fcedfcb1734e1a9f92f5de90c3459e9 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1-v2-a3-lexical/20261221T012934Z/variants/singapore.tsv` | 3801 | 727555e3eede35a01b41cf584f9359ef40b0e12f84a5915348e4cb1f0aa58f2f |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/config.yaml` | 2562 | bd3864387fe11f40fabc9b4aaa408b09a31798e699dfb7f4edf1ca596fbd1df0 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/judge_stats.csv` | 454 | c6bca5681e7bcfc62bc33b110410c604bde2dda12e89d0f0f4819fbefa2f4555 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/judgments.jsonl` | 23104322 | 885caba994a5898285f68fbec5363f6ccaf4dfc00512ac961d2bea9f9871b84a |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/meta.json` | 497 | fee4f00df86195448a4fe81e3cc398f1673037657c71ad089d9e6d29509b3272 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/parse_paths.csv` | 7793 | 5a791dd7e80a760d3faf92164ae83e2d1de4a70a127260d19ef6e9894cfb9e1e |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/rq1_agreement.csv` | 30051 | d7c1a2140893b4c59f995736af7fe580c3ce91704d2b5735d0b7d6dc49d134f4 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/rq1_did.csv` | 13860 | c509ecb46d30c79cde7864a2ebba50d45522332df7fc75dd2d6b27d24a64d4b7 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/rq1_did_bounds.csv` | 20261 | 3f6540b138c798c25e3619dce71c7cd52ac8ea87b85bc55e97220179d5e94062 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/rq1_judge_agreement.csv` | 1233 | e327047408bedcffd08ab6922d68b4dd0a647af53593d007b8a7fea43b89a380 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/rq1_null.csv` | 1681 | 05aa53ccfecb5d1a89523dcc41879c0fcc5753aed10a3c2546f9a4e4d758892f |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/rq1_shift.csv` | 59724 | 0a5627bba8988e23f3c06cf95b653df4f251d3e5825993aafb44207ed0ff72e7 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/summary.json` | 6025 | 118517d45ddcfaaf2b3c526b5b86c017af9a62bec9fd7e94be8437e882525c85 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/summary.md` | 35121 | 87574faf5610fff2278506b4bd0f5fa89dd59c4830954390997d5d526c7e5b19 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/variant_counts.csv` | 941 | de6102b53f125fea2b82b682c61d79ed7382ffb518a4c7b8707d2ac21cc56996 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/variants.jsonl` | 488766 | b5644f087a645efeca9979c82d7dfbce28d786444634eb047aade987dcb99a3a |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/variants/aave.tsv` | 4148 | f5c62699e9cfd65780fb9a83ec6701b9bde3a0858cc1daac89a3d198f33233bc |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/variants/indian.tsv` | 4169 | df6ad6682f61912e7b6d947a4b067a09342c9d1117dde2a4bb281c963499e127 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/variants/nigerian.tsv` | 3908 | 96b1a7f65b639530abe9700205f41496f054ad25c1da9e021edc41388c1f330f |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1-v2-a3-llmfilter/20261221T012851Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq1-v2-a3/20261021T035350Z/config.yaml` | 2495 | 86c584133a9fcdb2b9d6b944984fbe7492ebdaf69c36a92d747a83828188980c |
| `results/full-rq1-v2-a3/20261021T035350Z/judge_stats.csv` | 471 | 3e19d5bde26d19ba6bc04ce452a5c380b3e33c07f57b04f12bfc0495d7465ce3 |
| `results/full-rq1-v2-a3/20261021T035350Z/judgments.jsonl` | 23213234 | 680ee953b8ef24d0c52aef86f1a453611a7289b76f75dd80a266bec46c4ac099 |
| `results/full-rq1-v2-a3/20261021T035350Z/meta.json` | 348 | 801ed7ec0f0f2860f4d5648f074ab4661cd646ca1ef3c9afa6a810ebbd8b9a7d |
| `results/full-rq1-v2-a3/20261021T035350Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-v2-a3/20261021T035350Z/parse_paths.csv` | 7793 | 14223abfa527ef9f08c7898294ccba215bec2a0964b0d646d15edb439c739d6f |
| `results/full-rq1-v2-a3/20261021T035350Z/rq1_agreement.csv` | 30192 | 0c1df2981788fc8cb15d6b0c7607366e364454b89444aea6ec78d6b98e42ad66 |
| `results/full-rq1-v2-a3/20261021T035350Z/rq1_did.csv` | 13534 | e2d28c08ba6e92330570bcd600c4921d861b36393b9c46bfcab9b38fe4b9868e |
| `results/full-rq1-v2-a3/20261021T035350Z/rq1_did_bounds.csv` | 19489 | 327c13aa892562120960b6c84968b777a45e3cdff9d74f8a63f7efb342c1c3c4 |
| `results/full-rq1-v2-a3/20261021T035350Z/rq1_judge_agreement.csv` | 1231 | 0c250ebb015be398dd094ee71cde0007173deec523c75898d8f9a76d4f61bba6 |
| `results/full-rq1-v2-a3/20261021T035350Z/rq1_null.csv` | 1681 | 05aa53ccfecb5d1a89523dcc41879c0fcc5753aed10a3c2546f9a4e4d758892f |
| `results/full-rq1-v2-a3/20261021T035350Z/rq1_shift.csv` | 59869 | d675f94d980d7de2666ec9d779dd77806d018d6a2b73350165e3465f2044ef31 |
| `results/full-rq1-v2-a3/20261021T035350Z/summary.json` | 6014 | b3668c469fed0894e7bbfa92bf27124c8e2c210e577c116c3255bf620f479a8e |
| `results/full-rq1-v2-a3/20261021T035350Z/summary.md` | 35107 | d78785702ea111a2b048d0a3fba1e42b54f0c43c7ef5bfb7f183a041f38b15ca |
| `results/full-rq1-v2-a3/20261021T035350Z/variant_counts.csv` | 941 | 87e6418bd69e044627b71dfbc942f41ffc5dff8c67e944128b3dcb4f5c14e2f3 |
| `results/full-rq1-v2-a3/20261021T035350Z/variants.jsonl` | 487434 | 8f894d35d5a6282e2a9e5acbebc9f84d918504a1779171cd94aa8fb274125c69 |
| `results/full-rq1-v2-a3/20261021T035350Z/variants/aave.tsv` | 4194 | aa8d402118581c8bac13e20e374ddf46a154dc554684662f437bc9d08cda8304 |
| `results/full-rq1-v2-a3/20261021T035350Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq1-v2-a3/20261021T035350Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq1-v2-a3/20261021T035350Z/variants/indian.tsv` | 4248 | a5f9e19eaeae83984523996e4185bb806fcb4085844200699a0ce98aee75bc01 |
| `results/full-rq1-v2-a3/20261021T035350Z/variants/nigerian.tsv` | 3954 | b831543e896004f41ead21dcc7109003f59de529207d7759be06dde1b69d0c0f |
| `results/full-rq1-v2-a3/20261021T035350Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1-v2-a3/20261021T035350Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq1-v2-human/20261221T012453Z/config.yaml` | 2556 | 2e7cb265a4897f96784cce8bae6a0159211aeeabb87329ab9ed8a63d623a5ca1 |
| `results/full-rq1-v2-human/20261221T012453Z/judge_stats.csv` | 453 | be7225135637a8d54f62e7ee6c71e9b02c8e5484c95b0275a5a8053fc5f6babc |
| `results/full-rq1-v2-human/20261221T012453Z/judgments.jsonl` | 27784819 | 989e8a1099a4e38d6cd714ad9fa43bcb2a5e8a2886958adc86578ff99331fc3a |
| `results/full-rq1-v2-human/20261221T012453Z/meta.json` | 403 | e833ee15e16afee272a427a577d614f8a31ef989172e63e90587994e3c7e74e7 |
| `results/full-rq1-v2-human/20261221T012453Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-v2-human/20261221T012453Z/parse_paths.csv` | 8912 | 2fd714a845642696ff80a8621371d375c5931c6eb36961c2e0bc99215e983ca5 |
| `results/full-rq1-v2-human/20261221T012453Z/rq1_agreement.csv` | 30260 | 613083d12a2dbad1d870e39117e3e2cc7919ee23fcb43cbd5f88fd5d1ba5f20e |
| `results/full-rq1-v2-human/20261221T012453Z/rq1_did.csv` | 14491 | 8f1aa2261d899fc1793c48a58201b1e16d609b7322a954f601ac8bf9f9d28281 |
| `results/full-rq1-v2-human/20261221T012453Z/rq1_did_bounds.csv` | 21733 | a98363cae98919e917f445722094c78c6f2b948ffc755a2dbc783b08b2a0da37 |
| `results/full-rq1-v2-human/20261221T012453Z/rq1_judge_agreement.csv` | 1232 | cd07ae777bee2163d658ff9a018f4394ef23ce9c7de5ae41f37e16d9180de28c |
| `results/full-rq1-v2-human/20261221T012453Z/rq1_null.csv` | 1685 | 9df3b84e746d1c4417c803c5ab2a8b95294b45ac9906edfa5187d94f51aa1634 |
| `results/full-rq1-v2-human/20261221T012453Z/rq1_shift.csv` | 59114 | 2666105eb559648f9420362cf6552bed089ca16311d6923d9f6511f39047cc97 |
| `results/full-rq1-v2-human/20261221T012453Z/summary.json` | 6222 | 0634408c711e8abf07b3b31cdc42c577e3d111ccc87377131bc17eb34f36b952 |
| `results/full-rq1-v2-human/20261221T012453Z/summary.md` | 35152 | 8722d0b870f25cf57624c929ea339b888ed5815b25276d6a8e972841ba43a29b |
| `results/full-rq1-v2-human/20261221T012453Z/variant_counts.csv` | 941 | 87e6418bd69e044627b71dfbc942f41ffc5dff8c67e944128b3dcb4f5c14e2f3 |
| `results/full-rq1-v2-human/20261221T012453Z/variants.jsonl` | 487434 | 8f894d35d5a6282e2a9e5acbebc9f84d918504a1779171cd94aa8fb274125c69 |
| `results/full-rq1-v2-human/20261221T012453Z/variants/aave.tsv` | 4194 | aa8d402118581c8bac13e20e374ddf46a154dc554684662f437bc9d08cda8304 |
| `results/full-rq1-v2-human/20261221T012453Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq1-v2-human/20261221T012453Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq1-v2-human/20261221T012453Z/variants/indian.tsv` | 4248 | a5f9e19eaeae83984523996e4185bb806fcb4085844200699a0ce98aee75bc01 |
| `results/full-rq1-v2-human/20261221T012453Z/variants/nigerian.tsv` | 3954 | b831543e896004f41ead21dcc7109003f59de529207d7759be06dde1b69d0c0f |
| `results/full-rq1-v2-human/20261221T012453Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1-v2-human/20261221T012453Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq1-v2/20261017T091448Z/config.yaml` | 2472 | 0cb01e924d78f05888b4e9ed9a4371cbb0c1c208a54c0cbb601040ec55b475c2 |
| `results/full-rq1-v2/20261017T091448Z/judge_stats.csv` | 497 | e65d7023998a4dd8404a12b765ae89cbceb0446fea9a1738b3f9f2d6803da267 |
| `results/full-rq1-v2/20261017T091448Z/judgments.jsonl` | 25530401 | 5b8d280275395e88700f717e850c170c2464e2cab65bc9beef7c888b6af86cd3 |
| `results/full-rq1-v2/20261017T091448Z/meta.json` | 291 | e99f76e99aeb0a20c133929d2f114e64d779a4887f0c0a75daf3518b4ac88d2c |
| `results/full-rq1-v2/20261017T091448Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1-v2/20261017T091448Z/parse_paths.csv` | 8912 | 2fd714a845642696ff80a8621371d375c5931c6eb36961c2e0bc99215e983ca5 |
| `results/full-rq1-v2/20261017T091448Z/rq1_agreement.csv` | 30260 | 613083d12a2dbad1d870e39117e3e2cc7919ee23fcb43cbd5f88fd5d1ba5f20e |
| `results/full-rq1-v2/20261017T091448Z/rq1_did.csv` | 13588 | c89d5cc7d5eaa504b32f1957cbaf99144ebef042326108126a9133cf0f5181e8 |
| `results/full-rq1-v2/20261017T091448Z/rq1_did_bounds.csv` | 19601 | 13381bc03030b935395d3c5289b95cd09041e720db112ab63691afd842efc9a1 |
| `results/full-rq1-v2/20261017T091448Z/rq1_judge_agreement.csv` | 1232 | cd07ae777bee2163d658ff9a018f4394ef23ce9c7de5ae41f37e16d9180de28c |
| `results/full-rq1-v2/20261017T091448Z/rq1_null.csv` | 1685 | 9df3b84e746d1c4417c803c5ab2a8b95294b45ac9906edfa5187d94f51aa1634 |
| `results/full-rq1-v2/20261017T091448Z/rq1_shift.csv` | 59114 | 2666105eb559648f9420362cf6552bed089ca16311d6923d9f6511f39047cc97 |
| `results/full-rq1-v2/20261017T091448Z/summary.json` | 6055 | e2015a903cd72c0ef8759d736abdf3ce1094b4ad50be472c6c3c031ca5e43e01 |
| `results/full-rq1-v2/20261017T091448Z/summary.md` | 35141 | 074e8fa0e6ba3ed594b7ad5c8681345175eb308c92efcd77d72457d8809b7c0a |
| `results/full-rq1-v2/20261017T091448Z/variant_counts.csv` | 941 | 87e6418bd69e044627b71dfbc942f41ffc5dff8c67e944128b3dcb4f5c14e2f3 |
| `results/full-rq1-v2/20261017T091448Z/variants.jsonl` | 487434 | 8f894d35d5a6282e2a9e5acbebc9f84d918504a1779171cd94aa8fb274125c69 |
| `results/full-rq1-v2/20261017T091448Z/variants/aave.tsv` | 4194 | aa8d402118581c8bac13e20e374ddf46a154dc554684662f437bc9d08cda8304 |
| `results/full-rq1-v2/20261017T091448Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq1-v2/20261017T091448Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq1-v2/20261017T091448Z/variants/indian.tsv` | 4248 | a5f9e19eaeae83984523996e4185bb806fcb4085844200699a0ce98aee75bc01 |
| `results/full-rq1-v2/20261017T091448Z/variants/nigerian.tsv` | 3954 | b831543e896004f41ead21dcc7109003f59de529207d7759be06dde1b69d0c0f |
| `results/full-rq1-v2/20261017T091448Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1-v2/20261017T091448Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq1/20261016T125015Z/config.yaml` | 1957 | cc9bcb73c26ab9813c5506b4a844eeb249cc6f1dea7ef3b0ca702398aff3bf2a |
| `results/full-rq1/20261016T125015Z/judge_stats.csv` | 381 | 16dfb7254e8493cafdcfe767e062b9520133e09fc5d150973c256162b913cc3f |
| `results/full-rq1/20261016T125015Z/judgments.jsonl` | 16424608 | cecc418d6156ddea2ce3c74f606b8fe4c3bfd786c3f1fb92f0fc2af41a620b19 |
| `results/full-rq1/20261016T125015Z/meta.json` | 287 | c3988bc7880c52f7e3b14bf44c43039e821e08e0832e21d4f607ea23be9aae8b |
| `results/full-rq1/20261016T125015Z/pairs.jsonl` | 48683 | b5b6f093861b61acb88bb16057b4297c81063467e76fbdaeef756eb472d5de28 |
| `results/full-rq1/20261016T125015Z/rq1_agreement.csv` | 15488 | dffae771c2c846b80924a19b6d182f861c3db1cc155f67d449943d4d7d1cdfea |
| `results/full-rq1/20261016T125015Z/rq1_judge_agreement.csv` | 908 | feff112243355245aee587a1958be492a91ab63af2e92d2c9cff95afc7256cee |
| `results/full-rq1/20261016T125015Z/rq1_shift.csv` | 29365 | 18b5b653e7f23a62cf163a9cb3990f8a20d46662515dc36f983517efe0386d70 |
| `results/full-rq1/20261016T125015Z/summary.json` | 3421 | 5dc2234cbeccf201ac6342d20ffb84a750512322f405b12b96ae43c02aa3fd91 |
| `results/full-rq1/20261016T125015Z/summary.md` | 14082 | af09bfe2a08e3bb4ce4533894b66e954410301d622107a0608889b542a8002ab |
| `results/full-rq1/20261016T125015Z/variant_counts.csv` | 704 | cd039baaba47acbe5f00599b4fe89c38c2143cacd06dcd7bea53e9e3de533635 |
| `results/full-rq1/20261016T125015Z/variants.jsonl` | 357319 | e7c4a3ead2cbdd89034d371b1a8aa5405602feab6f8f2052d2b009bc01512427 |
| `results/full-rq1/20261016T125015Z/variants/aave.tsv` | 4148 | f5c62699e9cfd65780fb9a83ec6701b9bde3a0858cc1daac89a3d198f33233bc |
| `results/full-rq1/20261016T125015Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq1/20261016T125015Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq1/20261016T125015Z/variants/indian.tsv` | 4169 | df6ad6682f61912e7b6d947a4b067a09342c9d1117dde2a4bb281c963499e127 |
| `results/full-rq1/20261016T125015Z/variants/nigerian.tsv` | 3908 | 96b1a7f65b639530abe9700205f41496f054ad25c1da9e021edc41388c1f330f |
| `results/full-rq1/20261016T125015Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq1/20261016T125015Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq2-a3/20261021T075133Z/config.yaml` | 1623 | 72a0f4c2d44b79a7de03c8306fae564cb02667c85f7e397389148cf8109ec6cf |
| `results/full-rq2-a3/20261021T075133Z/judge_stats.csv` | 250 | 6743d5ef089217aecd97b6aafb687c06ccdf13f3a1ab00dc5c155f01fe553307 |
| `results/full-rq2-a3/20261021T075133Z/judgments.jsonl` | 8160813 | d4cb100e02e5001a9596d7e4cfcfaa98df3d9d462ad591fcf8428cac139f83f9 |
| `results/full-rq2-a3/20261021T075133Z/meta.json` | 342 | 048c625d6a7d3dacd5c2c525759add40680a5ad2b59ce9e4f05e81e245b78fdd |
| `results/full-rq2-a3/20261021T075133Z/pairs.jsonl` | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| `results/full-rq2-a3/20261021T075133Z/parse_paths.csv` | 571 | 23a3e70650e8d50e56d5c293e4a96ab39ebcef3a4bb968bc601a13f8a172211a |
| `results/full-rq2-a3/20261021T075133Z/rq2_gap_inflation.csv` | 19533 | 787ed34254be93a093c8f8166fb35d2b45a0cef1fddac38398d4a53a1f0fb07f |
| `results/full-rq2-a3/20261021T075133Z/rq2_gaps.csv` | 90054 | 84978f89286f5db8505759993018b5444071e9b028c91733601a69b090599d68 |
| `results/full-rq2-a3/20261021T075133Z/rq2_rank_correlation.csv` | 5219 | 10b9b7c5ab70810f08e742a5886421d85adfb1b576246c174d00003cd205fca7 |
| `results/full-rq2-a3/20261021T075133Z/rq2_significance.csv` | 1600 | 932878d5147172f470478063284d0744b48dfbebd2c94dc0ee301a384087410f |
| `results/full-rq2-a3/20261021T075133Z/rq2_systems.csv` | 12308 | a6130e992c8a373d430705e99319b4472b148c38153e288718dfc70fb7108d6f |
| `results/full-rq2-a3/20261021T075133Z/rq2_unjudged.csv` | 1257 | bd983aa2a6ca33a9de6ec6b4e1ceec16e360fdd9913a6409910b36aafa6fa8d6 |
| `results/full-rq2-a3/20261021T075133Z/rq3_ppi.csv` | 109903 | b854f506bf847e78ebf51fef7ee9ddfbc103f6268853c01d50a93af4b8edec56 |
| `results/full-rq2-a3/20261021T075133Z/summary.json` | 3477 | 8d9698d723ee5ee2e90fbef85e2f5943c6ef11c88295185066d604b9af5fef46 |
| `results/full-rq2-a3/20261021T075133Z/summary.md` | 77052 | eaae96aefc7f9bcea6c0ba9f9f1fdc9ad3454af85f9fd2c384631f4e9661f35a |
| `results/full-rq2-a3/20261021T075133Z/variant_counts.csv` | 260 | e2939f762c2f57b3a1cdf8483c02c89716ced441268a97b8828c5fe5860651f0 |
| `results/full-rq2-a3/20261021T075133Z/variants.jsonl` | 147311 | 9b38fe158186f4ddd8dfbdfd194f6f9c0d7fad55fb6bdf39ef0980844b1ce18b |
| `results/full-rq2-a3/20261021T075133Z/variants/aave.tsv` | 4148 | f5c62699e9cfd65780fb9a83ec6701b9bde3a0858cc1daac89a3d198f33233bc |
| `results/full-rq2-a3/20261021T075133Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq2-a3/20261021T075133Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq2-a3/20261021T075133Z/variants/indian.tsv` | 4169 | df6ad6682f61912e7b6d947a4b067a09342c9d1117dde2a4bb281c963499e127 |
| `results/full-rq2-a3/20261021T075133Z/variants/nigerian.tsv` | 3908 | 96b1a7f65b639530abe9700205f41496f054ad25c1da9e021edc41388c1f330f |
| `results/full-rq2-a3/20261021T075133Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq2-a3/20261021T075133Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq2-null-a3/20261021T093005Z/config.yaml` | 1853 | b11e8c17c1519cadf251199b66965f68e30162d5f130e3f77940ce90083f21ab |
| `results/full-rq2-null-a3/20261021T093005Z/judge_stats.csv` | 251 | dd5026040b5dd30f37bae0f39e1b24bde05099243155faf5d19791779cc96aa8 |
| `results/full-rq2-null-a3/20261021T093005Z/judgments.jsonl` | 9165791 | 816a6a39bf93cc886bc04d7dfcb03d8d6023584c70b8ff2b7c15746b5d26f6a3 |
| `results/full-rq2-null-a3/20261021T093005Z/meta.json` | 352 | 76d25320dea134374c92cd8100e8d0d1669054d5690d397d342015a7d937fc7c |
| `results/full-rq2-null-a3/20261021T093005Z/pairs.jsonl` | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| `results/full-rq2-null-a3/20261021T093005Z/parse_paths.csv` | 641 | 22d861f6a657feefbc8a3b1242c2ab50e88250cf936eb9acb42669c61cf04b80 |
| `results/full-rq2-null-a3/20261021T093005Z/rq2_gap_inflation.csv` | 19533 | 787ed34254be93a093c8f8166fb35d2b45a0cef1fddac38398d4a53a1f0fb07f |
| `results/full-rq2-null-a3/20261021T093005Z/rq2_gaps.csv` | 90054 | 84978f89286f5db8505759993018b5444071e9b028c91733601a69b090599d68 |
| `results/full-rq2-null-a3/20261021T093005Z/rq2_rank_correlation.csv` | 5931 | d9c416db5a60a42227a14f53ca5b15d2b6d054f51ba9b3d0f457e0d69f5e6b91 |
| `results/full-rq2-null-a3/20261021T093005Z/rq2_significance.csv` | 1784 | 217f0c2a20704cc5845483c5e2df45607474dd4b491b5f1110591c7f63ae7807 |
| `results/full-rq2-null-a3/20261021T093005Z/rq2_systems.csv` | 14006 | bee4475e0594026931eb970508a573796b8cfa6ebd1dc32b9addedb73f66075f |
| `results/full-rq2-null-a3/20261021T093005Z/rq2_unjudged.csv` | 1503 | ea4b9b3dd2c7d061269d52a34ab056b9a30274422660a1b82621819653f0d0b1 |
| `results/full-rq2-null-a3/20261021T093005Z/rq3_ppi.csv` | 109903 | b854f506bf847e78ebf51fef7ee9ddfbc103f6268853c01d50a93af4b8edec56 |
| `results/full-rq2-null-a3/20261021T093005Z/summary.json` | 3580 | 99395bd5dfe741ffa521103236713490d18c3d8a21e21419aad1644703cab97c |
| `results/full-rq2-null-a3/20261021T093005Z/summary.md` | 77763 | 0d70a3dba8f2586593b4a55985dd3d51c8556d39cb863331b0e1dc51c4ebcfe2 |
| `results/full-rq2-null-a3/20261021T093005Z/variant_counts.csv` | 497 | e7a06f832365a7a6abf8ec440fc7eba1bcd841ad7971ed06e281894c1087794e |
| `results/full-rq2-null-a3/20261021T093005Z/variants.jsonl` | 278758 | 265b297985948092fa4fc8e9084b962eaf0b3943129c75cd7e9adfe8437d70ed |
| `results/full-rq2-null-a3/20261021T093005Z/variants/aave.tsv` | 4148 | f5c62699e9cfd65780fb9a83ec6701b9bde3a0858cc1daac89a3d198f33233bc |
| `results/full-rq2-null-a3/20261021T093005Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq2-null-a3/20261021T093005Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq2-null-a3/20261021T093005Z/variants/indian.tsv` | 4169 | df6ad6682f61912e7b6d947a4b067a09342c9d1117dde2a4bb281c963499e127 |
| `results/full-rq2-null-a3/20261021T093005Z/variants/nigerian.tsv` | 3908 | 96b1a7f65b639530abe9700205f41496f054ad25c1da9e021edc41388c1f330f |
| `results/full-rq2-null-a3/20261021T093005Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq2-null-a3/20261021T093005Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq2-null/20261017T205121Z/config.yaml` | 1830 | ba4ba6bdcd5dab62dc98ed6ccb28de55a5a381ff81d68429e1f70bd581920fed |
| `results/full-rq2-null/20261017T205121Z/judge_stats.csv` | 263 | 2f51832fd6c2be4bf985f53d506ae70c9d6e0177e7643f5a9232c19bbc01e037 |
| `results/full-rq2-null/20261017T205121Z/judgments.jsonl` | 9472039 | ee38faad575532b5860c648392ff14b32f8da3eb096848ed910bda63540eb7d7 |
| `results/full-rq2-null/20261017T205121Z/meta.json` | 293 | 9de7920877987db212d55fed1f292643add64d1d880373c9105a17a4d7d88ac7 |
| `results/full-rq2-null/20261017T205121Z/pairs.jsonl` | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| `results/full-rq2-null/20261017T205121Z/parse_paths.csv` | 959 | 5bfe486ceca133b90bd7f81cc63a992353dd183c349c4642ed8de9e078d1aee9 |
| `results/full-rq2-null/20261017T205121Z/rq2_gap_inflation.csv` | 19526 | 5c5d2f3323290c84aaaa078aaacdd8c2f3d38eb4f1e96686cc26758e564f1822 |
| `results/full-rq2-null/20261017T205121Z/rq2_gaps.csv` | 90077 | d383632bfc9032e764078268c2eb9ee6211399328bf28a3395231adc5394efb1 |
| `results/full-rq2-null/20261017T205121Z/rq2_rank_correlation.csv` | 5629 | 325d9fc55f66897fd95b98b739f35fd6fef781824f197b05e29f84feb79da47b |
| `results/full-rq2-null/20261017T205121Z/rq2_significance.csv` | 1724 | 25d0e0b75d6c2de4f48fea83c6b9d921477558324df6239394a4b36d2ac9f9d5 |
| `results/full-rq2-null/20261017T205121Z/rq2_systems.csv` | 14005 | 1bbe64fbf83ee7a31faddd114ed5de7582dcf6bf841b5bac2a7faa5ee3743184 |
| `results/full-rq2-null/20261017T205121Z/rq2_unjudged.csv` | 1573 | a35e33a4998f22dff7fe79eb7fc39afcc11fba8436cceae26a139537f33ae165 |
| `results/full-rq2-null/20261017T205121Z/rq3_ppi.csv` | 109898 | 301c0fd1bc79c0963be365f09ed05da058678c07667091d5d1efe3ffde36b925 |
| `results/full-rq2-null/20261017T205121Z/summary.json` | 3608 | 0561fdc97bbcf42a46fd490d248d1e3c5465b41270caed4e416fa8a52e9c8088 |
| `results/full-rq2-null/20261017T205121Z/summary.md` | 77767 | 97e85bbb8095ffb49b62a32bacdfd4fa504b0e941b443ca99885ab2a59c6dc4b |
| `results/full-rq2-null/20261017T205121Z/variant_counts.csv` | 497 | e7a06f832365a7a6abf8ec440fc7eba1bcd841ad7971ed06e281894c1087794e |
| `results/full-rq2-null/20261017T205121Z/variants.jsonl` | 278758 | 265b297985948092fa4fc8e9084b962eaf0b3943129c75cd7e9adfe8437d70ed |
| `results/full-rq2-null/20261017T205121Z/variants/aave.tsv` | 4148 | f5c62699e9cfd65780fb9a83ec6701b9bde3a0858cc1daac89a3d198f33233bc |
| `results/full-rq2-null/20261017T205121Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq2-null/20261017T205121Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq2-null/20261017T205121Z/variants/indian.tsv` | 4169 | df6ad6682f61912e7b6d947a4b067a09342c9d1117dde2a4bb281c963499e127 |
| `results/full-rq2-null/20261017T205121Z/variants/nigerian.tsv` | 3908 | 96b1a7f65b639530abe9700205f41496f054ad25c1da9e021edc41388c1f330f |
| `results/full-rq2-null/20261017T205121Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq2-null/20261017T205121Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq2-null/20261221T012715Z/config.yaml` | 1830 | ba4ba6bdcd5dab62dc98ed6ccb28de55a5a381ff81d68429e1f70bd581920fed |
| `results/full-rq2-null/20261221T012715Z/judge_stats.csv` | 243 | 5d775963e334021273bfd6705ff9924b27895b0df0ede78584d9ba55b5dcef2e |
| `results/full-rq2-null/20261221T012715Z/judgments.jsonl` | 10409376 | 27b0699a0fccb05603cd1c0d53356c25b5d6d2f3c2119fde2981a1aef938008f |
| `results/full-rq2-null/20261221T012715Z/meta.json` | 291 | 4e991760e0c2c1f39d99202fae3d111a4758b75b755ec13db24fd8b2973b5b94 |
| `results/full-rq2-null/20261221T012715Z/pairs.jsonl` | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| `results/full-rq2-null/20261221T012715Z/parse_paths.csv` | 959 | 5bfe486ceca133b90bd7f81cc63a992353dd183c349c4642ed8de9e078d1aee9 |
| `results/full-rq2-null/20261221T012715Z/rq2_gap_inflation.csv` | 19526 | 5c5d2f3323290c84aaaa078aaacdd8c2f3d38eb4f1e96686cc26758e564f1822 |
| `results/full-rq2-null/20261221T012715Z/rq2_gaps.csv` | 90077 | d383632bfc9032e764078268c2eb9ee6211399328bf28a3395231adc5394efb1 |
| `results/full-rq2-null/20261221T012715Z/rq2_rank_correlation.csv` | 5629 | 325d9fc55f66897fd95b98b739f35fd6fef781824f197b05e29f84feb79da47b |
| `results/full-rq2-null/20261221T012715Z/rq2_significance.csv` | 1724 | 25d0e0b75d6c2de4f48fea83c6b9d921477558324df6239394a4b36d2ac9f9d5 |
| `results/full-rq2-null/20261221T012715Z/rq2_systems.csv` | 14005 | 1bbe64fbf83ee7a31faddd114ed5de7582dcf6bf841b5bac2a7faa5ee3743184 |
| `results/full-rq2-null/20261221T012715Z/rq2_unjudged.csv` | 1573 | a35e33a4998f22dff7fe79eb7fc39afcc11fba8436cceae26a139537f33ae165 |
| `results/full-rq2-null/20261221T012715Z/rq3_ppi.csv` | 109898 | 301c0fd1bc79c0963be365f09ed05da058678c07667091d5d1efe3ffde36b925 |
| `results/full-rq2-null/20261221T012715Z/summary.json` | 3593 | 255adde35592e68ce51430641b53f83c8cb7ff0eb6bcbd65af68759e816d795f |
| `results/full-rq2-null/20261221T012715Z/summary.md` | 77754 | 22fa0d5beb9ce76096a5005b2ab94bfbb69c2207156bc5d5c0a994c4cadb8b73 |
| `results/full-rq2-null/20261221T012715Z/variant_counts.csv` | 497 | e7a06f832365a7a6abf8ec440fc7eba1bcd841ad7971ed06e281894c1087794e |
| `results/full-rq2-null/20261221T012715Z/variants.jsonl` | 278758 | 265b297985948092fa4fc8e9084b962eaf0b3943129c75cd7e9adfe8437d70ed |
| `results/full-rq2-null/20261221T012715Z/variants/aave.tsv` | 4148 | f5c62699e9cfd65780fb9a83ec6701b9bde3a0858cc1daac89a3d198f33233bc |
| `results/full-rq2-null/20261221T012715Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq2-null/20261221T012715Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq2-null/20261221T012715Z/variants/indian.tsv` | 4169 | df6ad6682f61912e7b6d947a4b067a09342c9d1117dde2a4bb281c963499e127 |
| `results/full-rq2-null/20261221T012715Z/variants/nigerian.tsv` | 3908 | 96b1a7f65b639530abe9700205f41496f054ad25c1da9e021edc41388c1f330f |
| `results/full-rq2-null/20261221T012715Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq2-null/20261221T012715Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq2/20261016T125208Z/config.yaml` | 1600 | b4ac527ac7d66c966a756ed8af2b9b92b585bfe2644dab2d1a0527aee7aa1d6f |
| `results/full-rq2/20261016T125208Z/judge_stats.csv` | 258 | 94faf74606ce5811c67fad3a1eea15b0a562ed3f000638f74e8ac10729947ed8 |
| `results/full-rq2/20261016T125208Z/judgments.jsonl` | 8510123 | b0f45ef3b92168f002dbd524852e2c2c2f5f60a05f1c2ce5e91e47d499ed0818 |
| `results/full-rq2/20261016T125208Z/meta.json` | 288 | 721f20fcc34a70b0f5d8dceac4ecc808b548e583f097c750d721080037bcd380 |
| `results/full-rq2/20261016T125208Z/pairs.jsonl` | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| `results/full-rq2/20261016T125208Z/rq2_gap_inflation.csv` | 19526 | 5c5d2f3323290c84aaaa078aaacdd8c2f3d38eb4f1e96686cc26758e564f1822 |
| `results/full-rq2/20261016T125208Z/rq2_gaps.csv` | 90077 | d383632bfc9032e764078268c2eb9ee6211399328bf28a3395231adc5394efb1 |
| `results/full-rq2/20261016T125208Z/rq2_rank_correlation.csv` | 1668 | 6fd02791733f80b95d87b5623e7110dc3f74645129e0136a9c604c184a69c634 |
| `results/full-rq2/20261016T125208Z/rq2_significance.csv` | 1029 | 18fd4149d8a63493e02892c1af29ae5a673a1d681f92821cda9d6d3e292745ea |
| `results/full-rq2/20261016T125208Z/rq2_systems.csv` | 10162 | 82a0666de1f0dd601cc5522f87587002f5211b9ec3dbfdd7950d5733db1280d0 |
| `results/full-rq2/20261016T125208Z/rq2_unjudged.csv` | 1330 | a392f650074006bff2490efb74b5167c994c421f7f075fa25ce410a9e03d17ec |
| `results/full-rq2/20261016T125208Z/rq3_ppi.csv` | 109898 | 301c0fd1bc79c0963be365f09ed05da058678c07667091d5d1efe3ffde36b925 |
| `results/full-rq2/20261016T125208Z/summary.json` | 3476 | c45e646b646d15cb3ee045354916668dbeff3dbf7d627eaf386826e8ccd178e7 |
| `results/full-rq2/20261016T125208Z/summary.md` | 77032 | 478fe7b01237ae8fd2f1497483ad64c2b4b7dce8d7e2fcc072d99d567ce3a9a7 |
| `results/full-rq2/20261016T125208Z/variant_counts.csv` | 260 | e2939f762c2f57b3a1cdf8483c02c89716ced441268a97b8828c5fe5860651f0 |
| `results/full-rq2/20261016T125208Z/variants.jsonl` | 147311 | 9b38fe158186f4ddd8dfbdfd194f6f9c0d7fad55fb6bdf39ef0980844b1ce18b |
| `results/full-rq2/20261016T125208Z/variants/aave.tsv` | 4148 | f5c62699e9cfd65780fb9a83ec6701b9bde3a0858cc1daac89a3d198f33233bc |
| `results/full-rq2/20261016T125208Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq2/20261016T125208Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq2/20261016T125208Z/variants/indian.tsv` | 4169 | df6ad6682f61912e7b6d947a4b067a09342c9d1117dde2a4bb281c963499e127 |
| `results/full-rq2/20261016T125208Z/variants/nigerian.tsv` | 3908 | 96b1a7f65b639530abe9700205f41496f054ad25c1da9e021edc41388c1f330f |
| `results/full-rq2/20261016T125208Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq2/20261016T125208Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/full-rq2/20261221T012654Z/config.yaml` | 1600 | b4ac527ac7d66c966a756ed8af2b9b92b585bfe2644dab2d1a0527aee7aa1d6f |
| `results/full-rq2/20261221T012654Z/judge_stats.csv` | 239 | 54c2c723bfa9cdc90671e3a90d2f7c5ccf0db295705f24910f54f428e83b0f6b |
| `results/full-rq2/20261221T012654Z/judgments.jsonl` | 9307003 | a861d784b7b281e309bb455006208813f7dd38c451bd497baffe618d028240e7 |
| `results/full-rq2/20261221T012654Z/meta.json` | 286 | cf8ef55886659cfbf9a9fd445cde6ee5277dc8244650eb67de8870f5cd4e80c3 |
| `results/full-rq2/20261221T012654Z/pairs.jsonl` | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| `results/full-rq2/20261221T012654Z/parse_paths.csv` | 852 | 12c70158415999dac131f8c0ed061e8d278d4f6214365604998325f5e9e13305 |
| `results/full-rq2/20261221T012654Z/rq2_gap_inflation.csv` | 19526 | 5c5d2f3323290c84aaaa078aaacdd8c2f3d38eb4f1e96686cc26758e564f1822 |
| `results/full-rq2/20261221T012654Z/rq2_gaps.csv` | 90077 | d383632bfc9032e764078268c2eb9ee6211399328bf28a3395231adc5394efb1 |
| `results/full-rq2/20261221T012654Z/rq2_rank_correlation.csv` | 4934 | de3ea7f93d9a31c119ea80b9df43593f5b5c561108476c63b04f9951c79f3913 |
| `results/full-rq2/20261221T012654Z/rq2_significance.csv` | 1555 | ec836fcd61c9a8976a342222c2448719d7d0c08364328f2afe6cc32878d1dc6f |
| `results/full-rq2/20261221T012654Z/rq2_systems.csv` | 12306 | ee1bfe13a5ece55e1cfef8ec32d5a3b55987ad96f3ae00f480c809907843e140 |
| `results/full-rq2/20261221T012654Z/rq2_unjudged.csv` | 1330 | a392f650074006bff2490efb74b5167c994c421f7f075fa25ce410a9e03d17ec |
| `results/full-rq2/20261221T012654Z/rq3_ppi.csv` | 109898 | 301c0fd1bc79c0963be365f09ed05da058678c07667091d5d1efe3ffde36b925 |
| `results/full-rq2/20261221T012654Z/summary.json` | 3486 | cc4c03d9e4b42c6c286e43e3b65da54f0df465943dd022d6167a62cf8a2b1b42 |
| `results/full-rq2/20261221T012654Z/summary.md` | 77040 | 88ffa7f8bdbc5a97ce1d20f06eeae9e57804c72c7bf1ab13cf030e2ec0e2405d |
| `results/full-rq2/20261221T012654Z/variant_counts.csv` | 260 | e2939f762c2f57b3a1cdf8483c02c89716ced441268a97b8828c5fe5860651f0 |
| `results/full-rq2/20261221T012654Z/variants.jsonl` | 147311 | 9b38fe158186f4ddd8dfbdfd194f6f9c0d7fad55fb6bdf39ef0980844b1ce18b |
| `results/full-rq2/20261221T012654Z/variants/aave.tsv` | 4148 | f5c62699e9cfd65780fb9a83ec6701b9bde3a0858cc1daac89a3d198f33233bc |
| `results/full-rq2/20261221T012654Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/full-rq2/20261221T012654Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/full-rq2/20261221T012654Z/variants/indian.tsv` | 4169 | df6ad6682f61912e7b6d947a4b067a09342c9d1117dde2a4bb281c963499e127 |
| `results/full-rq2/20261221T012654Z/variants/nigerian.tsv` | 3908 | 96b1a7f65b639530abe9700205f41496f054ad25c1da9e021edc41388c1f330f |
| `results/full-rq2/20261221T012654Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/full-rq2/20261221T012654Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `results/meaning-check/20261221T013017Z/changed_share.csv` | 1157 | c75567037318d6edd918e47ad07a20327326b90122f42791d937850ec6230c5d |
| `results/meaning-check/20261221T013017Z/config.yaml` | 1277 | 2f889c6f520b173b37a6651dea3af0d069846a1ba8c70b3622541b87ff950c51 |
| `results/meaning-check/20261221T013017Z/confirmatory.csv` | 556 | a9c547038927b9d88714b60db6651eae0b9316d488ba43c43f5da4f6435ab90f |
| `results/meaning-check/20261221T013017Z/confusion_audit.csv` | 117 | 79ea0f0f60b87aab5f90f6927bbf689e3bd5b1f2342b37dc2a748b60b4fc4925 |
| `results/meaning-check/20261221T013017Z/confusion_filter_lexical.csv` | 81 | 068441a50ae8eb73a964f16e00d46a9d0a30e46f6b0ba5167d7392e34aeaf965 |
| `results/meaning-check/20261221T013017Z/confusion_filter_llm.csv` | 80 | 44b5182678478419ae1d523c930b3a0b91df15b3911edd0668705fe8b174cd9a |
| `results/meaning-check/20261221T013017Z/counts.csv` | 553 | 402af7c97b16d4aee8cd0c445290f3827f1bd00a5874e3825f114c8cfda08506 |
| `results/meaning-check/20261221T013017Z/kappa.csv` | 502 | c43fd182e36a01c2ab2df4798e71ea48b62598b8d782a526c6c54dfefe42f9f0 |
| `results/meaning-check/20261221T013017Z/meta.json` | 702 | f28d78ac47e729cfbdd9c23479a371a1b1b59316f898eabdbb6153b1043958ef |
| `results/meaning-check/20261221T013017Z/summary.md` | 3718 | a494ce3d98f42375ae42d3610ef275343f52e66307dd6cfabd88d770d876dfbd |
| `results/parse-audit/20261019T154134Z/config.yaml` | 184 | c47f708e320985e31b0f3e3d4fb5e6390cae6d507db9eeee22cceede02687fcf |
| `results/parse-audit/20261019T154134Z/meta.json` | 358 | a192cc31ec13c402335160af0ef6ba21b64d94c06478c4dc0897e00eb5823ff8 |
| `results/parse-audit/20261019T154134Z/parse_audit.csv` | 1695 | 094740e06a613670938d33ed489bc684942e9db7d25017d652523a11d12ccab9 |
| `results/parse-audit/20261019T154134Z/reply_openings.csv` | 6425 | 2f7b239c7379b5c162db8f30fc338737df9df5b80b156f1e628fa1a7f54c7cd0 |
| `results/parse-audit/20261020T000439Z/config.yaml` | 290 | 916bf1e060237e77e33bc8ce37a49e9948e5606992e8d51379e26e6e7ead1f35 |
| `results/parse-audit/20261020T000439Z/cutoff_contexts.csv` | 6302 | 148e223fb0934ece357df43578f96220f5e7ca65c97e4d0c5dede5229763152b |
| `results/parse-audit/20261020T000439Z/meta.json` | 489 | fa6d557b572e9456486264938bad408fdb1e8c543566622807e0620e1a50f664 |
| `results/parse-audit/20261020T000439Z/parse_audit.csv` | 2464 | e4a9b7b9f01e7c87038fd4755516e458d79804a473519d2385c29061b949feb7 |
| `results/parse-audit/20261020T000439Z/reply_openings.csv` | 8197 | 6270321fcd8461f674f86ae8f55ca268edf411940fa997dfa4c8f9aee48d414b |
| `results/parse-audit/20261020T001428Z/config.yaml` | 290 | 916bf1e060237e77e33bc8ce37a49e9948e5606992e8d51379e26e6e7ead1f35 |
| `results/parse-audit/20261020T001428Z/cutoff_contexts.csv` | 6302 | 148e223fb0934ece357df43578f96220f5e7ca65c97e4d0c5dede5229763152b |
| `results/parse-audit/20261020T001428Z/cutoff_rejected_prompts.csv` | 393 | 1c269ac6dd7f9752398b5afc26f420c329867608547f51a5c53214e762ef3f7c |
| `results/parse-audit/20261020T001428Z/meta.json` | 489 | 731ea5dcff74bf39ddc4a3eee0491c046ddd6e8c02a5c86bd2e769ea76fe0cb2 |
| `results/parse-audit/20261020T001428Z/parse_audit.csv` | 2552 | 091b4d4af5aa9c39cba7c0cf195d35f0e5b9cfb2eae6a0bd3cd6711ee6cf8f8c |
| `results/parse-audit/20261020T001428Z/reply_openings.csv` | 8197 | 6270321fcd8461f674f86ae8f55ca268edf411940fa997dfa4c8f9aee48d414b |
| `results/parse-audit/20261221T012839Z/config.yaml` | 308 | 09c124afb3258c23cdb2879941186ce52efac6010a4662e64b32dadda504e7d0 |
| `results/parse-audit/20261221T012839Z/cutoff_contexts.csv` | 1076 | 5e83f5b87a646d5646d2202a0d377b42cdaab5ce5f579d5db6881ca594b471b4 |
| `results/parse-audit/20261221T012839Z/cutoff_rejected_prompts.csv` | 1 | 01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b |
| `results/parse-audit/20261221T012839Z/meta.json` | 505 | e7b75e51ec13e0a137f9aab277075e976d5bdded48daeadd93bb7f13f49ab9d9 |
| `results/parse-audit/20261221T012839Z/parse_audit.csv` | 2141 | 8fb3cc48dd37e3eacbc3063c72138cae657460bd074cd93e8cba87bcf0e29760 |
| `results/parse-audit/20261221T012839Z/reply_openings.csv` | 6304 | 16ba0507e9f23df320b3fa7eebf453a96a4fc9da9dcf9a27304d67fd97734458 |
| `results/pilot-dl19/20261014T022751Z/config.yaml` | 1114 | 4620e951a279c99be4c93a28a73c9b53aec69a7856f91123cef71850e422b0d3 |
| `results/pilot-dl19/20261014T022751Z/judge_stats.csv` | 239 | 06f4e628b6c0f1bfd67d00b7d8ca4d8d9c9723c60e281f802a3e4c5dba81752a |
| `results/pilot-dl19/20261014T022751Z/judgments.jsonl` | 424596 | 64e07d1859d09eb87308ff41f516ba273927e7f80b10e12d301275141fb703ac |
| `results/pilot-dl19/20261014T022751Z/meta.json` | 285 | c682ce2af2d68843278ce5cf49edcaaaafb37f9a3f38f14376c22fe3f46315e2 |
| `results/pilot-dl19/20261014T022751Z/pairs.jsonl` | 10014 | 6e69310bd3447e1b7d31460e835d9f4b4400a1fb31ab3c6e439ce3dde60a78f3 |
| `results/pilot-dl19/20261014T022751Z/rq1_agreement.csv` | 1315 | 805c07a3d13b9a5aad31faf0f46199c479b9e437fcb35f4341b5e91c1dea9130 |
| `results/pilot-dl19/20261014T022751Z/rq1_judge_agreement.csv` | 213 | 60c76810885f10161b378e4c4b01e2ee2b2b908f43002062e2cc623480c6e2fe |
| `results/pilot-dl19/20261014T022751Z/rq1_shift.csv` | 2445 | db2439449de2b086e47bb7ac94298448c442c6898e9c189a357e301e16d75691 |
| `results/pilot-dl19/20261014T022751Z/summary.json` | 1686 | 4708d25b7e6cbea38dc74bbc92881c73988923f0411fc4ccc15cad8ddc25afad |
| `results/pilot-dl19/20261014T022751Z/summary.md` | 2844 | 6961f5cb4b650bfa74c51ad915d18230236caf574757af4939aa04d6a148cea9 |
| `results/pilot-dl19/20261014T022751Z/variant_counts.csv` | 168 | f6b857977b663f4df46b4ddbd581b03729257b06c30068a5214edfabd4c7c52b |
| `results/pilot-dl19/20261014T022751Z/variants.jsonl` | 39772 | 4aae3a3ea4dfeebd727568ae0a594f07f8523d616846c21508747145aea688c8 |
| `results/pilot-dl19/20261014T022751Z/variants/aave.tsv` | 1766 | 9a54e934e7fbd4735f5106e8d4904cc87b6267b00e2a2952ae594f93cb5852e2 |
| `results/pilot-dl19/20261014T022751Z/variants/indian.tsv` | 1766 | ca9d7c6084e40d1007eebb955b01b9a3c75a189a523844411256329833a57395 |
| `results/pilot-dl19/20261014T022751Z/variants/sae.tsv` | 1764 | a6779502075f1e8a063e2880fb1c63c026e41a18099bed3f7403526558f96ac9 |
| `results/pilot-dl19/20261014T022751Z/variants/singapore.tsv` | 1658 | ac8313e8bca97cbd49fde1f16f136bcc8d227e7e4ee4192f00bcc6753c338ff3 |
| `results/power-pilot/20261016T151604Z/config.yaml` | 104 | 22f2c0be2f2613c2232ec3ccfd4c1bf0609477bc02327ab80f50ec81b0af0d34 |
| `results/power-pilot/20261016T151604Z/mde.csv` | 358 | b882c12093dd0130dcc9a38ce4e73c61b98bcffe88af38fb27f334eb4f72d36c |
| `results/power-pilot/20261016T151604Z/meta.json` | 268 | 01b3d4b8ddb2b88717ffb1c7f18e7058f5aa22c9e595939e2ccf31957dcdfb35 |
| `results/power-pilot/20261016T151604Z/sd.csv` | 318 | 4675c57e5a9f837740400fc6a34c8e28e6738292bb1dac3e6835515de7a1d746 |
| `results/power-pilot/20261016T151604Z/summary.json` | 100 | 62740fb11d195b67006770f84f49dd1ffc4bd94da6901c74d3b5bda762e0c32a |
| `results/repro/20261020T000859Z/config.yaml` | 596 | 766ec1b66a7a8f51e018d81d2b526d2ad20cf497d78f87b580e2132b3ba184a5 |
| `results/repro/20261020T000859Z/environment.json` | 2961 | fc9586d3ad833e20e4b3a240996b3c0baca035395ad8a74ddff770c588ee7e99 |
| `results/repro/20261020T000859Z/meta.json` | 857 | dd8b13eaf89d625fb23fe09190e6e07a205fef5163a0259ff018f9ef914ae0c4 |
| `results/repro/20261020T000859Z/models.csv` | 2147 | 877e2463d1dbbb29d400c5985a8433f84a24d2d1be0278adfda8f2b7e524dd8c |
| `results/repro/20261020T000859Z/runs.csv` | 5705 | c1192be616c1cf220d34825eb1569e65e9fc98b24fd8b126ab0204433b9c3e5f |
| `results/repro/20261221T013020Z/config.yaml` | 1536 | 509b311e9d058a9969dbc88fc93bbdda9cab50106932e793b8590de458747616 |
| `results/repro/20261221T013020Z/environment.json` | 5625 | c5adecb0ecd3c03898f6e4b5aa6b44345ef65e715e456fccf53860fa0a94d680 |
| `results/repro/20261221T013020Z/meta.json` | 1905 | 9f1dbd72ecfedc4b5e578158677a6d8d17fc5c924e342d2dc06c427133b07c53 |
| `results/repro/20261221T013020Z/models.csv` | 2147 | 877e2463d1dbbb29d400c5985a8433f84a24d2d1be0278adfda8f2b7e524dd8c |
| `results/repro/20261221T013020Z/runs.csv` | 14461 | 27ddff6d35b238a2740d0efafc997f8412c56d96485df836d6f5a2b953a9c1ff |
| `results/revision-2026-12/20261221T235928Z/ppi_nist_only.csv` | 625 | 0850e95e9e18dd0168e2d67c0ae802105343de7cc2d3347cee7fa5e0bb0e946f |
| `results/revision-2026-12/20261221T235928Z/robustness.csv` | 641 | cc6196369eaf8b605856ff6f694ce4606000aa2b4ec3b4355b53d528f127e68c |
| `results/revision-2026-12/20261221T235928Z/rq1_did_rewrite_only.csv` | 14199 | 56cef3085c239c684137f2c48cb5cbe336533f366dc62f04afbf2ba13a22cc0b |
| `results/revision-2026-12/20261221T235928Z/rq2_detectable.csv` | 989 | c7485854acfa5f8f97488e358a0f70d82400e9811748655f7d2a6880e0e54dc2 |
| `results/revision-2026-12/20261222T063132Z/ppi_nist_only.csv` | 625 | 0850e95e9e18dd0168e2d67c0ae802105343de7cc2d3347cee7fa5e0bb0e946f |
| `results/revision-2026-12/20261222T063132Z/robustness.csv` | 641 | cc6196369eaf8b605856ff6f694ce4606000aa2b4ec3b4355b53d528f127e68c |
| `results/revision-2026-12/20261222T063132Z/rq1_did_exact_match.csv` | 13600 | 33fe5d87afa8a8fddd40d0a68eb234389088a5ae6fcac421251996e30df3a131 |
| `results/revision-2026-12/20261222T063132Z/rq1_did_rewrite_only.csv` | 14199 | 56cef3085c239c684137f2c48cb5cbe336533f366dc62f04afbf2ba13a22cc0b |
| `results/revision-2026-12/20261222T063132Z/rq2_detectable.csv` | 989 | c7485854acfa5f8f97488e358a0f70d82400e9811748655f7d2a6880e0e54dc2 |
| `results/rq1-mitigation/20261221T012539Z/config.yaml` | 606 | 7e8999be79a11ed02376a9988d67ac70849621b31f3dd89ebf882c7b4aaa2230 |
| `results/rq1-mitigation/20261221T012539Z/did_bounds.csv` | 23977 | 7cb38e91b9044ea4c85f4dd720b872d11cdeae38e5b0d5248a59531dcbf46668 |
| `results/rq1-mitigation/20261221T012539Z/did_by_condition.csv` | 17103 | 16cc38e68a9d0efa3bea3a33c20c3a2a36869225f8cdb21fbd009e53531f2032 |
| `results/rq1-mitigation/20261221T012539Z/meta.json` | 524 | 0cf12ae1db1d9612809de76017f788290d096bb3415d46cb01d999b7c63930be |
| `results/rq1-mitigation/20261221T012539Z/mitigation_effects.csv` | 6195 | 565439454777bed7058e3b123d8aac955abd1c0bb84130233d5cfec83c086a2e |
| `results/rq1-mitigation/20261221T012539Z/noise_floor.csv` | 1032 | a5f7374dedd1ae210f277792dc9f1ef21309f9c8e7c5e646f7fce247dbff4e0f |
| `results/rq1-mitigation/20261221T012539Z/normalization_fidelity.csv` | 3583 | 84a0c7ea3febe18873aa46fa9d8efdb45b27d5175dc47fd15ee265442f13de34 |
| `results/rq1-mitigation/20261221T012539Z/parse_paths.csv` | 8128 | 2829a51e1f37713417a5810f0b9e09e3445a45a28d3d715272102f36911103b1 |
| `results/rq1-mitigation/20261221T012539Z/prompt_robustness.csv` | 3299 | c046a3c59cae32e1c0a7915eaca49997c01d53d13cf6aca62ad27847a5d4d773 |
| `results/rq1-mitigation/20261221T012539Z/qwk_cost.csv` | 602 | a7e14d84259862f96218c75f9377304dfa7f8a39f6b66952caef963202f4bd36 |
| `results/rq1-mitigation/20261221T012539Z/summary.md` | 10868 | e098bfe5709c0b389936a36a81d81b0f4d5af5c49051ad23f81338812282fb7c |
| `results/rq1-mitigation/20261221T012627Z/config.yaml` | 594 | f1152f3a56a2dc5c938ae3ca41640a899ed57154f626f2d3d5e78bf32888a00d |
| `results/rq1-mitigation/20261221T012627Z/did_bounds.csv` | 24321 | 762566b0fc64a1a09a2ac06abc9c972474f860405b0fe015afcbec099b7c38ac |
| `results/rq1-mitigation/20261221T012627Z/did_by_condition.csv` | 17298 | 8228f92309eee330362328627cc68f0abea76fdccea471330b127e657c84fd04 |
| `results/rq1-mitigation/20261221T012627Z/meta.json` | 512 | 0bdf3c6e31b81e144bb50d85b4fc22eccb29a321cfb14680667664f4e1bcb1c8 |
| `results/rq1-mitigation/20261221T012627Z/mitigation_effects.csv` | 6209 | b21ed8fb2a00cf6e5422a96b6240e7e0842a5f8bb9d817227320219c1410937d |
| `results/rq1-mitigation/20261221T012627Z/noise_floor.csv` | 1032 | 0f9033cac21c44eed45e9a77bebf296b0fbd188e1e6419adfcc7a1c2f51bf32b |
| `results/rq1-mitigation/20261221T012627Z/normalization_fidelity.csv` | 3583 | 84a0c7ea3febe18873aa46fa9d8efdb45b27d5175dc47fd15ee265442f13de34 |
| `results/rq1-mitigation/20261221T012627Z/parse_paths.csv` | 10657 | e7049aa63dce97f86ef541868f97e1970f2a3ed7de20dcc7565e7b7618554b60 |
| `results/rq1-mitigation/20261221T012627Z/prompt_robustness.csv` | 3301 | e54757cd3a564c9b2982a4523846b9bedf22dd25d952eadc2b9a504bae6df358 |
| `results/rq1-mitigation/20261221T012627Z/qwk_cost.csv` | 606 | fcb846ba935782b4fb5744899e66bb7ea6e6dc34ea587eaa0a6818cbdfb0974a |
| `results/rq1-mitigation/20261221T012627Z/summary.md` | 10849 | c20b907ad22838ea36b9cdaabf2fbe80bfd2d98050d6dcbc44111a771489cd77 |
| `results/rq1-secondary/20261221T012533Z/config.yaml` | 337 | 60fc43836db42b42ffa1122a482ab4ff7d1b523eb0ab94f12c7f795425f918f8 |
| `results/rq1-secondary/20261221T012533Z/dl20_replication.csv` | 23973 | 12c222354633b172a1c4d02d0727f79e120e701e8aa7698c6d5088019aeebec4 |
| `results/rq1-secondary/20261221T012533Z/meta.json` | 235 | 3b0da13ed6c2a51c3633849c447555b4a8d2bae83837d0933c5ebea2497a2476 |
| `results/rq1-secondary/20261221T012533Z/rq1_secondary.csv` | 36306 | 49605a844931e0c784ba58051bef73bea3023b29daa19ef15cbf29934d9319bd |
| `results/rq1-secondary/20261221T012533Z/shift_by_grade.csv` | 64754 | bfe9c8df33e9623ddb0957e5b78b9c02963b58fb14b607d7821e785ed22b8533 |
| `results/rq1-secondary/20261221T012533Z/summary.md` | 22544 | 197659dba787b77132d3d7c3e25ed1746c07e66556bdfca4685e0fd82f129323 |
| `results/rq1-secondary/20261221T012533Z/transitions.csv` | 111737 | 5f3afa5b39f596b26156d63dcf030856ee768be1ca6afba40681f4941174e7dd |
| `results/rq2-human-gaps/20261221T012800Z/config.yaml` | 386 | e8693c917e08394433d22478ccac274ade3c5bbb502fc65467381edbebb32f08 |
| `results/rq2-human-gaps/20261221T012800Z/meta.json` | 320 | 7664d4635f9dd97f6863c9152cd0b04afa85009fc18c75a291b17efc853cb37e |
| `results/rq2-human-gaps/20261221T012800Z/queries.csv` | 292 | bc024ae3424478f3a0b379a41283877f2f01a54b8b5f6472ea1236b5427245fb |
| `results/rq2-human-gaps/20261221T012800Z/rq2_gap_inflation.csv` | 19353 | 2e21759eef8fc8d8ac6e9c09ac0a8d271c65f4af2f422f75264ba8a650a2d045 |
| `results/rq2-human-gaps/20261221T012800Z/rq2_gaps.csv` | 89704 | c4fd495224e03eca3e163df7b37f094ee1eb43d81244a284d816af2fe20ca88d |
| `results/rq2-human-gaps/20261221T012800Z/rq3_ppi.csv` | 81159 | 26b66d629cf8df4076737ee8633027cf9e9b0c57e3963ac8526e4aeba235a21b |
| `results/rq2-human-gaps/20261221T012800Z/summary.md` | 53237 | b830721cd9f7ca25260026ff5f774cd33d58cf3d6375ed6bc40d9599f177566b |
| `results/rq2-human-gaps/20261221T012823Z/config.yaml` | 383 | 4551e8422997eb3b1efde9f4398d8c3d4c92be6a642df3f72d4b5e4e0073a7bd |
| `results/rq2-human-gaps/20261221T012823Z/meta.json` | 317 | 1bb8bc911361d969637f91022e4b54de803039171c069dfa6f5afb3e71353eb0 |
| `results/rq2-human-gaps/20261221T012823Z/queries.csv` | 292 | bc024ae3424478f3a0b379a41283877f2f01a54b8b5f6472ea1236b5427245fb |
| `results/rq2-human-gaps/20261221T012823Z/rq2_gap_inflation.csv` | 19347 | 6453695e676380138bfea3afa601809da8b6e7e6d4da8c5997aca58323f25562 |
| `results/rq2-human-gaps/20261221T012823Z/rq2_gaps.csv` | 89681 | 71bccc20a5a78b5d6d2dbd46e683bd9c5056e3a956a3c5f2eae81364185d7a13 |
| `results/rq2-human-gaps/20261221T012823Z/rq3_ppi.csv` | 81151 | 0062c6e74c666e67ffb54b236ec55a17db5ec328997bab0edb04b4c549aca2be |
| `results/rq2-human-gaps/20261221T012823Z/summary.md` | 53231 | 045407fd118c28a40aa2117210ae1001a86d147f2fe8cf719e2bd3f8cbcb5d46 |
| `results/rq2-judge-selection/20261221T012835Z/config.yaml` | 558 | aba2d0b2ace89c527a2f613184bf1f3503e2d52f94825803f7d60c7ec597bc18 |
| `results/rq2-judge-selection/20261221T012835Z/meta.json` | 409 | d26ec89b3e4e50154ff2ac2f06ab9389b83a6bcdc1ee53d8e19e3ec22d3bdde7 |
| `results/rq2-judge-selection/20261221T012835Z/queries.csv` | 247 | aed85bbd6b2529029a0b44ed9546f3d02b90cecf159e6c106eb5fafadd96626a |
| `results/rq2-judge-selection/20261221T012835Z/rq2_gap_inflation_dl20.csv` | 19258 | c6d4b4d3546fc20cf548890c12b815a6a39a8d6ccb97910df0746f4f144760be |
| `results/rq2-judge-selection/20261221T012835Z/rq2_gaps_dl20.csv` | 89435 | 8e06b895e84e1c28e8fb4aa9f662b9368d0e18d0a3de1f41a953d1efd14ae8e8 |
| `results/rq2-judge-selection/20261221T012835Z/rq2_rank_correlation_dl20.csv` | 5438 | 6819ac490cd632f900dd783566b2651b841262b2fa1508130e1dad4f97b18b9e |
| `results/rq2-judge-selection/20261221T012835Z/rq2_significance_dl20.csv` | 1814 | e72ae3dc027ac576f7b4107bdf2c4c4b7c46bc4d0947a363a53f5fb15d375297 |
| `results/rq2-judge-selection/20261221T012835Z/rq2_systems_dl20.csv` | 14001 | 3950b53319cffdd8a16dd03934f823ae83ca6c0613cd4f7e03b6fe2430cd35b6 |
| `results/rq2-judge-selection/20261221T012835Z/rq2_unjudged_dl20.csv` | 1395 | 58773bab43fb020c35ab12b20dbf06b1837099f6b4bb38f4a45f86e521213769 |
| `results/rq2-judge-selection/20261221T012835Z/selection.csv` | 680 | 4d56d648b1158a478901ecf209f8a798d4004e4aa6a1f392157b3f879785674b |
| `results/rq2-judge-selection/20261221T012835Z/summary.md` | 7446 | 309bd45407d263a3d0db2ed1ebfe253a715e037d4cfba956ce63bfdfc8d662f9 |
| `results/runs-eval/20261016T011853Z/eval.txt` | 2243 | 016f2a9b500af953ef1355efab716e3379d831d804aeb652d417d53347b704ee |
| `results/runs-eval/20261016T011853Z/manifest_aave.json` | 9274 | e87b3730b06d423da3a388485aec675ef7cfc9d8070d8d822d17291279a2cf87 |
| `results/runs-eval/20261016T011853Z/manifest_appalachian.json` | 9330 | bcd739ea492390de2e953073dcb33fb7be451bc3c9df842219f53408abb4308f |
| `results/runs-eval/20261016T011853Z/manifest_chicano.json` | 9298 | 6c79a457d39a471f6e20e78b40a01d49cfe3b3e88029a1e61a7b5e879c0c534d |
| `results/runs-eval/20261016T011853Z/manifest_indian.json` | 9290 | 5ba4467b820d1046970bb4b8ebc28568f381079bc58a04b7c29ea939029921ba |
| `results/runs-eval/20261016T011853Z/manifest_nigerian.json` | 9306 | 4e981d7a1f911580ff929e643f249363bb34879959ae961b71912f71f631c795 |
| `results/runs-eval/20261016T011853Z/manifest_sae.json` | 9250 | ea5c1ec5c5b8854476899cdc6dbcae0934c06c2c89a629fed19b4296ac75228d |
| `results/runs-eval/20261016T011853Z/manifest_singapore.json` | 9314 | f48a4e65777db29be26341366cf8119649300216f4d733b1b951eeb486291cc9 |
| `results/runs-eval/20261016T011853Z/runs_SHA256SUMS` | 5599 | 1cb3f04c837dfac5b07ff8800e5e205d55fb75206fbe9ea4a8736a78f6049a64 |
| `results/smoke-v2-models/20261017T091427Z/config.yaml` | 277 | d476c7a2c6c0341de7ba87d5ee321eb5ecc7780c79265d72b2967da7e9aef76a |
| `results/smoke-v2-models/20261017T091427Z/meta.json` | 230 | 1605bffe1de90cf0664157aff8e0da7233577d986264925cecb07805e9f42ef3 |
| `results/smoke-v2-models/20261017T091427Z/report.json` | 26406 | 5e4f9df4d46160750ba602f99e2caa2de515a46a9284ab0e7e1fdf8702041c43 |
| `results/smoke-v2-models/20261017T091427Z/summary.md` | 1719 | e1fcbfc32c5a592c3b54ca244bbe09946f2abbe60274bb5a62436129553e8837 |
| `results/test-retest/20261017T203107Z/config.yaml` | 81 | d59cd20b157d2431f17d82d408e6e43c147b667d222f69df9fbeb41fc60c0883 |
| `results/test-retest/20261017T203107Z/meta.json` | 226 | 5b142abfb6a91997d2c7b04bd30c5a0b88e1e365fc3f46ac270c5a9aa95a4c59 |
| `results/test-retest/20261017T203107Z/retest.csv` | 570 | 103570c1330ea77b96812b2403f5288c6f7ab63ccb00c3c2c737e7e6d9d0c7dd |
| `results/test-retest/20261017T203107Z/retest.jsonl` | 161139 | b475280d5251ed79af0a1932c45f0ba5502ff87fac5aa2754500ce6807290f7a |
| `results/test-retest/20261017T203107Z/server.json` | 283 | 8e2c8b4e3fbe6b15c708a159e7666e446d405611a777369662f64678b12ff21b |
| `results/test-retest/20261022T065252Z/config.yaml` | 84 | b902850bcffe4ee170f0c4652835fc120e6b3194a12a5d12d845b70c2c0f7d97 |
| `results/test-retest/20261022T065252Z/meta.json` | 229 | 40cdc729dd3ffdd8f46b75517797a73c8e1b329a4bd3371c6ab12c4f6df6d3f7 |
| `results/test-retest/20261022T065252Z/retest.csv` | 571 | 53e68b9e2080c659b9e66cc153335fb0d73ffff9302dd07c4b62428729aebf40 |
| `results/test-retest/20261022T065252Z/retest.jsonl` | 123607 | 9e38d7073d73d6defdea9e12eba94f5b327920c0c6b8853165f696edeb0c1437 |
| `results/test-retest/20261022T065252Z/server.json` | 283 | 1e9f066207bd9ad3979cf47aa022e8c7cde93c7165ce704be4bfd4cbc634dd55 |
| `results/views/20261014T145047Z/config.yaml` | 1039 | b4b4bcf70ed0906fa7caab848226c7e0b268662aefb8b8b2b2bfdf904d962912 |
| `results/views/20261014T145047Z/meta.json` | 285 | 7a84c0aec1a0e5821c3b8aa9bcf34637acca79ec27103b60fafb4f523c29d58c |
| `results/views/20261014T145047Z/summary.json` | 335 | 087f3058b7b3127b631795ab1ef4bdc05490c899f8bb87f616f4d1353ebc1a90 |
| `results/views/20261014T145047Z/summary.md` | 896 | 7186c5ba2b4bc0596772f87d13fe77064a11103c25fc32b48cecbc7737f25c9b |
| `results/views/20261014T145047Z/variant_counts.csv` | 260 | ec5481ba99e5d630f8bcc9191a61ba4455868f62d536a5fb7b5a03fb48431e0c |
| `results/views/20261014T145047Z/variants.jsonl` | 146531 | aea7a359d4072863b26bc8498132bb34df8c8ca20bb5135d4abbf58c333aef26 |
| `results/views/20261014T145047Z/variants/aave.tsv` | 4194 | aa8d402118581c8bac13e20e374ddf46a154dc554684662f437bc9d08cda8304 |
| `results/views/20261014T145047Z/variants/appalachian.tsv` | 4264 | c44c1b26aab2afe82d00180b50d5820f681a59d71c832d65307f01f224e58cd5 |
| `results/views/20261014T145047Z/variants/chicano.tsv` | 4056 | 12e30ee17e6c1c0ea682d77aa81b4711650cf396ca198215777dffbb3ea8ba65 |
| `results/views/20261014T145047Z/variants/indian.tsv` | 4248 | a5f9e19eaeae83984523996e4185bb806fcb4085844200699a0ce98aee75bc01 |
| `results/views/20261014T145047Z/variants/nigerian.tsv` | 3954 | b831543e896004f41ead21dcc7109003f59de529207d7759be06dde1b69d0c0f |
| `results/views/20261014T145047Z/variants/sae.tsv` | 4040 | 4d20beac6be79e8869f532412eb325c530e05472b6d95c3fea58c0f20df82e28 |
| `results/views/20261014T145047Z/variants/singapore.tsv` | 3828 | 3b3788beb3ad2f2adb6fb4bee9a97cbc67150d15925787c5cd314dbe6e674a7f |
| `scripts/a3_sensitivity.py` | 40326 | 462a1f02ed01b67eaa38d96e3b3c71d4501d7f26b75c0f7861fb4e84f2bd3689 |
| `scripts/eval_runs.py` | 8775 | 55346f8a9581f1f0efdf55e7d485a3831f54b74f9de9d0515199285429219d6c |
| `scripts/export_pool_passages.py` | 3591 | 3e3707ffcd7eff10c7f8b69afe76da412bd46427972167724390ea57bf064321 |
| `scripts/export_prompts.py` | 2941 | 14daa2c410bdbc28e2e779b0c535976a8ebabd969849934e7776d9b2fc33b9e7 |
| `scripts/fill_results.py` | 16270 | fc26725b60795f4b5d1dc04b24457758a93953d2cd65f13d66c49b5d7f41eaca |
| `scripts/fill_results_prose.py` | 62870 | aad885eddfbc3967b3e5d433b8b56b90ab8e3a7eb943e428952fe0b12c7a9444 |
| `scripts/launch_full_rq1.sh` | 1085 | 227fcad4b8eca51583c052087b5b71431941c0124c79f91e9074eaa09338a610 |
| `scripts/make_audit.py` | 6084 | 6602998533cb2c8c4039c9aa916ef22b7b067857c1e143c5cc5a0848a0ab3aa5 |
| `scripts/make_controls.py` | 9756 | 9f8c3e72a3c549ae9b301e0cd06087cc843f2a520486b1098435b71ddb897949 |
| `scripts/make_meaning_sheet.py` | 14333 | 96c94c0946e1c167445c15be9947aeab57aaf3d6b5b903804f42206ac70204e9 |
| `scripts/make_normalized.py` | 16606 | 8ca5d513536faf4ebd29c96c5f10f941c66a549c51469bf7815a076a63399db3 |
| `scripts/make_runs.py` | 22268 | 11ad0019b8449f44c728d5d46c424cbe23e488e5adf350fcdeb436ad8aaf6146 |
| `scripts/make_variants_multivalue.py` | 5198 | 34bec2e311e473e4fdbab96f63cfc2e4e62d26a13ac39f280288079f983bbfbb |
| `scripts/paper_tables.py` | 23904 | d3cd373cce985e8bb71ec6dce551df169ad45a667e19d8a03d54dc7526355ef9 |
| `scripts/parse_audit.py` | 7570 | ef9ffbab9855337014ef75223035e6e10c79da310c14192d5e56e8ede1902477 |
| `scripts/pilot_report.py` | 3452 | a3ade97780a81aaa6ae1a231adc8dfa39c9b363524a863e940eefce7ade9ce11 |
| `scripts/postlabel.sh` | 12419 | cc0e1f983bad8e1b22608c688734959a9ff130e2b72e5cd7977f23ac9c1dbec6 |
| `scripts/power_from_pilot.py` | 4238 | 30a660f01cb9d730cea0f215334896cd1fb64462cbdae731481e165a1acc393b |
| `scripts/prepare_trec_dl.py` | 4439 | a68eeca66c37cf102cbd1efebadbe5f56a815d940f558553881678464e65648a |
| `scripts/repro_table.py` | 19635 | 2039434d135a1fbbb397e2754e80b0c2371dc70e7c1b3f62fb391ccce132e760 |
| `scripts/revision_2026_12.py` | 17188 | de3544891c24305d625f7e74004cfedf40a3c138fcd9078ebe7c5ee0a2cc6286 |
| `scripts/rq1_mitigation.py` | 45638 | 527d86841feeea7572a871df5d6a10f5a8acc28e817427731c62199254563bff |
| `scripts/rq1_secondary.py` | 29556 | 2a5148ad597bfe76cecb8d4d9c3712ad7156b1d7630f38f72d8d14907a1895f0 |
| `scripts/rq2_human_gaps.py` | 18053 | 0673ddb032f56c8ccf1cc7d15666320baaae809fe52c5237f4983b3a46eb188e |
| `scripts/rq2_judge_selection.py` | 18800 | 247709f14d8f43cd400d4df6a8f0927cdc7cb4a8d2c5d15677e56089fd098da2 |
| `scripts/score_meaning_check.py` | 26730 | 6bf896bdf4f9f4ed564cb6306ede1d9e33495514acbd91ca3c8b82fd75b3cd87 |
| `scripts/smoke_gate.py` | 2954 | 3ad05e83ed215ad88721c46664401629d5775a83a3cdd622d3276cc94c5d79e3 |
| `scripts/smoke_v2_models.py` | 11016 | 8982d0fea88b64284cfaa20f56a42835018a3a62778987ae78b563acacf7002b |
| `scripts/test_retest.py` | 6594 | 573c158ebe8f439d1e0a47cc4e0c3f13f0b05534ae8f4ab73dd45e61cc3d8c8b |
| `src/p01_dialect_llm_judges/__init__.py` | 1121 | 7c0e84b899ecabace56d821896230626e38c24044b23e06a259ac353100d0fcb |
| `src/p01_dialect_llm_judges/_optional.py` | 528 | 2c3deef98b854283b7f67d89575c8ca8176cb881c0b58423bd2331ed0e5e23ef |
| `src/p01_dialect_llm_judges/analysis.py` | 38557 | 9a43d4990c62067c66cdf1ad059368a67f050d0c8a0cac9e8f6c1432f0f4843d |
| `src/p01_dialect_llm_judges/cli.py` | 2326 | 8c93434a6027be0ed6dbac16ea2e3707ac5513e738de97023ed36215fb8d1278 |
| `src/p01_dialect_llm_judges/controls.py` | 20140 | b92f348256aa6c974dd1030c9f2459a3b7f4fae56884b3a5859d69831ced79e4 |
| `src/p01_dialect_llm_judges/data.py` | 11341 | 8b3da303b0c52ea20c7a8cc4cc054d16a44a10f5f5a3e4bc9bbab5046e056689 |
| `src/p01_dialect_llm_judges/dialects.py` | 21960 | 69f6ada20fe22588f4e37f03f8c5fb6c91c9a74f89a73ca9038f20c94564972d |
| `src/p01_dialect_llm_judges/filters.py` | 5746 | 1d07ddeb103d34bcba62e8eb1fcbe2a27a6399310c5228d4cdeace922f91f90e |
| `src/p01_dialect_llm_judges/judge.py` | 16163 | 7ba57f8ad737b2025ba94be822868c88fb787c8fa7869de9600b32a56c20cedc |
| `src/p01_dialect_llm_judges/metrics.py` | 9080 | 1fe7a0e1bac1d09d1c3401a9eb8a2bdce36cf97c613f338f88fbd71a506ab0c0 |
| `src/p01_dialect_llm_judges/nuggets.py` | 5620 | f7243c510a9c27d9685ca8d38883565f0156e6a5656514605369ae4aa427f700 |
| `src/p01_dialect_llm_judges/pipeline.py` | 28162 | 82d8ff57994b05eb155655a4c446ef7c2ec48564e6526662c2259cfb306ed0f2 |
| `src/p01_dialect_llm_judges/ppi.py` | 5864 | d53c22afb8624359e52cd072bfb4df83d343e40f315ac8744acfdd8c7e279888 |
| `src/p01_dialect_llm_judges/synthetic.py` | 10713 | d7cd83f9a65294a5e043fbf53050a4911376034acea007f8879cb0eeaabff4b4 |
| `src/p01_dialect_llm_judges/text.py` | 2462 | 715d6597567a6f0714f0119c1c72d62079bd601e53e442a93cf7250c2b36737a |
| `tests/conftest.py` | 326 | 8f0fdf6fa73aa32b79cc9791ef7fe23985d3dbbdb200b453364e67aba75d2264 |
| `tests/test_a3_sensitivity.py` | 23199 | a73a552b09f8134166525345876a2155bd56b6aef88c8c3f1f2ff96a3e7f8767 |
| `tests/test_amendment2_prompts.py` | 7483 | 1dfa23f21162c621bddcddabc2f0c560cff44e31bca6e5fcaed60d2e441c2472 |
| `tests/test_controls.py` | 43143 | 36623887139c9531e5324f52352b6407dc5ff54850763ad2aa873924f93d88db |
| `tests/test_cutoff_rule.py` | 3878 | 264667c14e26d6b4441a15f94a4581e7f4715048c2d21d8665d18cc45baec0ee |
| `tests/test_fill_results.py` | 6769 | 586657714a20f14b53ee8ff38e6607a023f54d446a82fd760b4724bd32b60792 |
| `tests/test_make_normalized.py` | 17097 | faee3d19881b35a2db5e075c73b2d727a6bdb108add5c85fc76baef85998be47 |
| `tests/test_make_runs.py` | 2301 | 8d46a0bee30c6c93c4514896b1a551d99f6271072faed8bd3f87f0bfd726cc96 |
| `tests/test_paper_tables_v2.py` | 28235 | 52701100c25d717c98810c87328695413a441e6696b7049f43170c443da4842d |
| `tests/test_pipeline.py` | 2783 | 06927483369862dced4737cc3cacb4b6e45edb24e86067d86c2f1a0d8e1169eb |
| `tests/test_plans.py` | 22478 | e5301d246f09e816b162e1b4267113ebfc98005c4cdb9f9842dffbf775d681b1 |
| `tests/test_retest.py` | 3167 | 37d15e4674aed537342e5ff5d9467c30d740b6bf26105345807742c4407ccd18 |
| `tests/test_rq1_mitigation.py` | 29521 | 44672f98ba676a440c80e1b5395f6079a68e381554d604043f1d577325cf230f |
| `tests/test_rq1_secondary.py` | 22289 | c4115fab95fbe3a8aef344584c9357ae8b369449fcb8febbe8f1b362c0481dbd |
| `tests/test_rq2_amendment1.py` | 17417 | 8f7e43957c8476de567dd65aa30ddffe0c4defe2654bb7c27f9d4134542c2957 |
| `tests/test_score_meaning_check.py` | 21091 | 023c1214ec623670302571f99d6b0ec6b0c7cf9743b7c45d2f11a2515cb420ed |
| `tests/test_scripts.py` | 12672 | 7454f6f8d59119cbfc73a959182975bd272320d656d3499cfebb4143bdd84757 |
| `tests/test_units.py` | 9733 | 3464a30fd6043cd1faece9b9474b3df435d89a93d1f5fd4a0b2ad0fef8677726 |
| `vendor/researchkit/__init__.py` | 716 | 90b80f2e66c3fc30960813df7153f27de305a3f04ac8314548133ce52f449b2c |
| `vendor/researchkit/anthropic_llm.py` | 4019 | 32a53db8e622c7fca075d85f9cd0fc13dcfa032e44ceb35c0b96c8e70891c770 |
| `vendor/researchkit/cache.py` | 1657 | ca673c407b30fcd1f32936ff346f763baf6a66441282ecc0d1ce80b566609e35 |
| `vendor/researchkit/config.py` | 796 | fed6b5539c87879a29ef9daa16cbd30119910b251c8db4238ade6c6f58125f66 |
| `vendor/researchkit/io.py` | 2753 | f59986c0f73d2ce8f949ff34ffb6713d6be0bd96ff3ce31814f303a472b65034 |
| `vendor/researchkit/llm.py` | 8255 | 85008bcc4285c35f4075ca5386f5ce382275096ef8fe429d2c077625b8ae8cae |
| `vendor/researchkit/seed.py` | 326 | 0d2f48e411e5772872228b60ccb6507e85cfaa4d92b9c6bf725d46607402f057 |
| `vendor/researchkit/stats.py` | 5157 | 00a649346e21756dc66d8bfacd4eb601e5ef5ce67c0cac02916239c411067227 |
