# Judged in Dialect: Do Small Open LLM Relevance Judges Treat English Varieties Alike?

Code, configurations, derived data and saved runs for the manuscript of the same title by
Gokulraj Muthukumar (Northeastern University; ORCID 0009-0000-7557-7320).

## The study

Five small open LLM relevance judges (Llama 3.1 8B, Gemma 3 12B, Phi-4 14B, Qwen 2.5 14B and
gpt-oss-20b, served locally with Ollama) label TREC Deep Learning 2019 and 2020 passages with
UMBRELA's prompt. Each query is rewritten with Multi-VALUE into six synthetic English varieties
(African American English, Indian English, Colloquial Singapore English, Nigerian English,
Appalachian English and Chicano English) and paired with a standard-English rewording, and each
judge labels the same passages under every version. RQ1 asks whether the labels shift with the
variety, RQ2 whether system orderings and measured dialect gaps move, and RQ3 whether
prediction-powered inference with a few human-labelled queries gives valid intervals. The plan
and its three amendments were timestamped before any RQ1 confirmatory output was opened
(`docs/osf/`; the manuscript gives the details).

## Contents

| Path | What it holds |
|---|---|
| `src/p01_dialect_llm_judges/` | the study code: data export, variety rewrites, filters, the judge runner and label parser, metrics, prediction-powered inference and the RQ1-RQ3 analyses |
| `scripts/` | one script per stage or analysis; the `Makefile` calls them |
| `configs/` | the configuration of every run; `configs/prompts/` holds the prompts (UMBRELA's under Apache 2.0, see `NOTICE.md`) |
| `tests/` | unit tests and an offline end-to-end run |
| `data/` | the derived data: query lists, NIST qrels, the Multi-VALUE rewrites, the standard-English controls and null edits, the meaning-check sheets and the author's labels, and the retrieval systems' runs (ranked passage IDs). `data/README.md` says how each file is made; it was written for the working copy, where these files are not committed. |
| `results/<name>/<UTC timestamp>/` | every saved run the manuscript cites: its resolved configuration, git commit, environment and outputs, with a readable `summary.md`. Judge runs keep every label with the reply it was parsed from (`judgments.jsonl`). |
| `vendor/researchkit/` | a small shared helper package the code imports |
| `RELEASE.md` | every file of the export with its size and SHA-256, the cited runs, what was left out and the lines changed for this release |
| `docs/osf/` | the plan, its three amendments and their implementation notes as timestamped, each with an OpenTimestamps proof; `TIMESTAMPS.md` says what each proof covers and how to verify it. `docs/` also holds the copy of amendment 2 that `tests/test_amendment2_prompts.py` checks the prompts against, with its recorded SHA-256. These files were added after the export, so `RELEASE.md` does not list them. |
| `LICENSE`, `DATA_LICENSE.md` | the MIT License for the code; the terms of the data (below) |

## Not included

- **MS MARCO passage text.** Runs and data refer to passages by ID. `make data` and
  `make pool-passages` regenerate the text with `ir_datasets`, under Microsoft's terms.
- **The model request cache** (`.cache/`), which holds passage text. Without it, any stage that
  labels pairs calls the models again, including the reruns that originally took every label
  from the cache.

## Running it

- Python 3.13 with numpy, scipy, pandas, pyyaml, httpx and pytest, plus `requirements.txt`
  (`ir_datasets`). Multi-VALUE and the retrieval runs need their own conda environments
  (`requirements.txt`, `data/runs/README.md`).
- `make test` runs the unit tests and an offline end-to-end run on synthetic data, with no
  model and no download.
- The header of the `Makefile` lists every stage, its configuration and its output folder.
- The judges run locally with Ollama: `llama3.1:8b`, `gemma3:12b`, `phi4:14b`, `qwen2.5:14b` and
  `gpt-oss:20b` (settings in `configs/full_rq1_v2.yaml`). The model, serving and hardware
  records are in `results/repro/`.
- A few targets use tools outside this repository and do not run here: `smoke-v2` and `retest`
  restart Ollama with a local script, `paper` and `verify-refs` build and check the manuscript,
  and `scripts/postlabel.sh` timestamps files with a local helper.

## Terms

The code is under the MIT License (`LICENSE`). The data terms are in `DATA_LICENSE.md`. In short:

- every query text (the original queries, rewrites, controls and null edits) derives from MS MARCO
  queries, and the judges' replies can quote MS MARCO passages; both are released for
  non-commercial research use only, under MS MARCO's terms;
- UMBRELA's prompt keeps its Apache 2.0 notice, and the TREC qrels are NIST's public judgments;
- the other derived data are under CC BY 4.0.

## Citing

Please cite the manuscript and this archive; `CITATION.cff` gives the archive's DOI.
