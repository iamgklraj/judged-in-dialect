# System runs for RQ2

Ranked lists of 8 retrieval systems for every query view of the 97 judged TREC DL 2019+2020
passage queries (43 DL19 + 54 DL20), for comparing system orderings under NIST labels and
under LLM-judge labels.

- **Layout:** `data/runs/<view>/<system>.run`, TREC format `qid Q0 docid rank score tag`
  (tag = system), top 100 per query, all 97 queries in every file; `data.load_runs_dir`
  reads them. `<view>/manifest.json` records, per file, the settings (queries SHA-256,
  depth, model revision, ...), versions, device, wall time and the file's SHA-256.
- **Order:** scores have 6 decimals and each list is written in the order trec_eval and
  `data.read_run` read it (score descending, ties by docid descending), so the rank column,
  trec_eval and the pipeline agree.
- **Status (2026-10-14):** complete -- 8 systems x 7 views = 56 runs. The 35 neural runs ran on
  MPS after p03's GPU job ended (12:55); `data/runs/.neural_done` (14:16) marks that all of them
  exist and `scripts/eval_runs.py data/runs --strict` passed (`logs/runs_eval.log`).
- **Not committed:** the monorepo `.gitignore` ignores every `runs/` directory -- this README
  too, unless un-ignored (e.g. `!projects/*/data/runs/README.md`). Rebuild with the commands
  below. Terms: MS MARCO passages are for non-commercial research; models under MIT (BGE, E5)
  or Apache-2.0 (MiniLM), per their model cards.

## Query views

| view | queries file | queries changed vs SAE |
|---|---|---|
| sae | `data/processed/trec-dl-2019-2020/queries.tsv` (byte-identical to `views/sae.tsv`) | -- |
| aave | `data/processed/trec-dl-2019-2020/views/aave.tsv` | 73 / 97 |
| indian | `.../views/indian.tsv` | 90 / 97 |
| singapore | `.../views/singapore.tsv` | 90 / 97 |
| nigerian | `.../views/nigerian.tsv` | 64 / 97 |
| appalachian | `.../views/appalachian.tsv` | 57 / 97 |
| chicano | `.../views/chicano.tsv` | 16 / 97 |

The variety files come from `make views` (`views/SOURCE.txt`: `results/views/20261014T145047Z/`):
every Multi-VALUE rewrite is kept (no meaning filter), and unchanged queries carry the SAE text.

## Systems

| system | kind | definition |
|---|---|---|
| `bm25` | first stage | BM25 k1=0.9, b=0.4 (Pyserini/Anserini defaults; Lucene reports `BM25(k1=0.9,b=0.4)`) |
| `bm25-tuned` | first stage | BM25 k1=0.82, b=0.68 (Pyserini's tuned values for MS MARCO passage) |
| `bm25-rm3` | first stage | BM25 k1=0.9, b=0.4 + RM3 at `LuceneSearcher.set_rm3` defaults: fb_terms=10, fb_docs=10, original_query_weight=0.5 (Anserini's Java RM3, filter_terms=True) |
| `rr-bge-reranker-base` | cross-encoder | `BAAI/bge-reranker-base` @ `2cfc18c9`, raw logit, max 512 tokens |
| `rr-minilm-ce` | cross-encoder | `cross-encoder/ms-marco-MiniLM-L-6-v2` @ `233902d2`, raw logit, max 512 tokens |
| `rr-bge-large` | bi-encoder | `BAAI/bge-large-en-v1.5` @ `d4aa6901`, CLS pooling, cosine; queries prefixed "Represent this sentence for searching relevant passages: "; max 512 |
| `rr-e5-large` | bi-encoder | `intfloat/e5-large-v2` @ `f169b11e`, mean pooling, cosine; "query: " / "passage: "; max 512 |
| `rr-minilm-bi` | bi-encoder | `sentence-transformers/all-MiniLM-L6-v2` @ `c9745ed1`, mean pooling, cosine; max 256 |

- **Index:** Pyserini's prebuilt `msmarco-v1-passage` (Lucene; `lucene-inverted.msmarco-v1-passage.20221004.252b5e`,
  md5 `678876e8c99a89933d553609a0fd8793`, 2.17 GB download, 2.5 GB unpacked, 8,841,823 passages,
  stored raw text and docvectors) in `~/.cache/pyserini/indexes/`.
- **First stage:** 1000 hits fetched, ordered as above, cut to 100 -- the same top 100 as a
  1000-deep run read by trec_eval.
- **Rerankers** rescore the `bm25` top 100 (all five share `bm25`'s candidate set, hence its
  recall@100), with passage text from the index (`searcher.doc(docid).raw()` -> JSON `contents`).
  Pooling, prefixes and lengths follow each pinned snapshot's sentence-transformers config
  (`1_Pooling/config.json`, `sentence_bert_config.json`); bi-encoder scores are cosines of
  L2-normalised embeddings, cross-encoder scores the single logit. fp32, `torch.inference_mode`,
  models loaded offline from `~/.cache/huggingface/hub` at the pinned commits.

## Environment (conda env `p01-pyserini`)

| component | version |
|---|---|
| Python | 3.12.14 (conda-forge `hd1323d7_1_cpython`) |
| Java | openjdk 21.0.10 (conda-forge `hff8554d_22`; Azul Zulu 21.48+17-CA), JVM heap capped at 4 GB (`-Xmx4g`) |
| Pyserini | 2.4.0 (PyPI, 2026-08-27, the latest release), bundling `anserini-2.3.0-fatjar.jar` |
| pyjnius / numpy / pandas | 1.9.0 / 2.5.4 / 3.0.6 |
| torch / transformers / tokenizers | 2.14.1 / 5.19.0 / 0.23.3 |
| huggingface-hub / safetensors / onnxruntime | 2.2.0 / 0.8.0 / 1.31.0 |
| faiss | not installed (not needed: nothing here searches a dense index) |

Rebuild:

```bash
conda create -n p01-pyserini -c conda-forge --override-channels python=3.12 openjdk=21
/opt/miniconda3/envs/p01-pyserini/bin/pip install pyserini==2.4.0
/opt/miniconda3/envs/p01-pyserini/bin/hf download cross-encoder/ms-marco-MiniLM-L-6-v2 \
  --revision 233902d25c440f23af6f7d6e94d2946bac0bee0a \
  config.json model.safetensors special_tokens_map.json tokenizer.json tokenizer_config.json vocab.txt
```

The other four models were already in the Hugging Face cache. The first `make runs`
downloads the index; `LuceneSearcher.from_prebuilt_index('msmarco-v1-passage')` was verified to
reproduce the top-10 docids and scores of Pyserini's README example ("what is a lobster roll?").

Gotchas handled in `scripts/make_runs.py`:

- Pyserini 2.x keeps its cache in `<cwd>/.cache/pyserini` whenever `<cwd>/.cache` exists, and this
  project has one (LLM caches), so a run from the project folder downloads a second 2.2 GB copy.
  The script pins `PYSERINI_CACHE=~/.cache/pyserini`.
- `python -m pyserini.search.lucene --bm25` without `--k1/--b` applies k1=0.82, b=0.68 to MS MARCO
  passage, while the Python `LuceneSearcher` defaults to 0.9/0.4. The script always sets both.
- Calling the env's python directly skips conda activation, so `JAVA_HOME` (`<env>/lib/jvm`) is set
  by the script (and by the Makefile).

## Commands

```bash
make runs VIEW=sae                       # all 8 systems; SYSTEMS=lexical|neural|all|bm25,rr-e5-large,...
for v in aave indian singapore nigerian appalachian chicano; do make runs VIEW=$v; done
make runs-eval                           # the sanity tables below (scripts/eval_runs.py)
```

`make runs` = `<env>/bin/python scripts/make_runs.py <QUERIES> data/runs/<VIEW> --systems <SYSTEMS> --depth 100 --skip-existing`
(`QUERIES` defaults to the view's file above). `--skip-existing` rebuilds a run only if it is
missing, was edited, or was made from other queries or settings; `RUNS_FLAGS=` forces a rebuild.
Other options: `--device auto|mps|cpu` (auto = MPS, CPU with `--torch-threads 6` if MPS runs out of
memory), `--batch-size 32`, `--threads 4` (Lucene), `--xmx 4g`.

## Sanity check: nDCG@10 on SAE queries

`trec_eval` = the trec_eval bundled in the Anserini 2.3.0 jar, called as Pyserini's reproduction
pages call it (`-c -m ndcg_cut.10`: graded gains, every judged query); `pipeline` = this
project's `data.read_run` + `metrics.ndcg_at_k`. Published = Pyserini's two-click reproduction
page for MS MARCO V1 passage, <https://castorini.github.io/pyserini/2cr/msmarco-v1-passage.html>
(read 2026-10-14; the same values are in pyserini 2.4.0's `2cr/msmarco-v1-passage.yaml`), rows
"BM25 (k1=0.9, b=0.4)", "BM25 (k1=0.82, b=0.68)", "BM25+RM3 (k1=0.9, b=0.4)".

| system | DL19 trec_eval | DL19 pipeline | DL19 published | DL20 trec_eval | DL20 pipeline | DL20 published |
|---|---|---|---|---|---|---|
| bm25 | 0.5058 | 0.5058 | 0.5058 | 0.4796 | 0.4796 | 0.4796 |
| bm25-tuned | 0.4973 | 0.4973 | 0.4973 | 0.4876 | 0.4876 | 0.4876 |
| bm25-rm3 | 0.5216 | 0.5216 | 0.5216 | 0.4896 | 0.4896 | 0.4896 |
| rr-bge-reranker-base | 0.7272 | 0.7272 | -- | 0.6882 | 0.6882 | -- |
| rr-minilm-ce | 0.7267 | 0.7267 | -- | 0.6747 | 0.6747 | -- |
| rr-bge-large | 0.7015 | 0.7015 | -- | 0.6453 | 0.6453 | -- |
| rr-e5-large | 0.7057 | 0.7057 | -- | 0.6761 | 0.6761 | -- |
| rr-minilm-bi | 0.6424 | 0.6424 | -- | 0.6081 | 0.6081 | -- |

The three BM25 systems reproduce the published values to the fourth decimal (no gap to
investigate), and `python -m pyserini.eval.trec_eval -c -m ndcg_cut.10 dl19-passage|dl20-passage <run>`
(Pyserini's own qrels) gives the same numbers, so the project's qrels match Pyserini's. trec_eval
and the pipeline agree for every run. Pyserini publishes no row for the rerankers; every one lifts
nDCG@10 by 0.13-0.22 over the `bm25` list it reorders. The one model card with a TREC DL number,
`cross-encoder/ms-marco-MiniLM-L-6-v2`, reports 74.30 nDCG@10 on DL19 without naming its
candidate set; reranking the BM25 *top 1000* with the same code (CPU, 43 DL19 queries) gives
0.7489, so the lower 0.7267 here comes from the 100-deep candidate list, not the implementation.

nDCG@10 under NIST labels by view (all 97 queries; `make runs-eval`):

| system | sae | aave | appalachian | chicano | indian | nigerian | singapore |
|---|---|---|---|---|---|---|---|
| bm25 | 0.4912 | 0.4857 | 0.4874 | 0.4947 | 0.4703 | 0.4957 | 0.5000 |
| bm25-tuned | 0.4919 | 0.4839 | 0.4852 | 0.4954 | 0.4674 | 0.4949 | 0.4950 |
| bm25-rm3 | 0.5038 | 0.4986 | 0.4898 | 0.5025 | 0.4812 | 0.4939 | 0.5022 |
| rr-bge-reranker-base | 0.7055 | 0.6987 | 0.6921 | 0.7046 | 0.6821 | 0.6803 | 0.6837 |
| rr-minilm-ce | 0.6977 | 0.6888 | 0.6826 | 0.6986 | 0.6817 | 0.6821 | 0.6790 |
| rr-bge-large | 0.6702 | 0.6577 | 0.6574 | 0.6723 | 0.6434 | 0.6524 | 0.6498 |
| rr-e5-large | 0.6892 | 0.6651 | 0.6715 | 0.6872 | 0.6698 | 0.6650 | 0.6619 |
| rr-minilm-bi | 0.6233 | 0.5993 | 0.6059 | 0.6223 | 0.6060 | 0.6139 | 0.6069 |

(Unfiltered rewrites, so part of each gap can come from rewrites that changed the need.)

## Determinism

- Lexical runs are byte-identical across reruns and Lucene thread counts (checked: 1 vs 4 threads).
- A query whose text is unchanged from SAE gets exactly SAE's list in every view (checked by
  `make runs-eval`: 24 aave, 40 appalachian, 81 chicano, 7 indian, 33 nigerian, 7 singapore
  unchanged queries; 0 differing lists for all 8 systems, and identical 6-decimal scores).
- Rerankers score each query on its own (the query alone, then its candidates in BM25 order in
  batches of 32), so a query's list depends only on its text, the model, the device and the
  batch size -- not on the other queries of the view. All 35 neural runs used MPS; a rerun on
  CPU would differ in the last float bits, so keep one device per study.
- Every reranker list holds exactly the `bm25` top-100 candidates of its view (checked for all
  runs, with full coverage, contiguous ranks and non-increasing scores).

## Runtimes (Apple M4 Pro, 24 GB; memory under pressure from another job)

Seconds per run (97 queries), from the manifests:

| system | sae | aave | indian | singapore | nigerian | appalachian | chicano | device |
|---|---|---|---|---|---|---|---|---|
| bm25 | 2 | 3 | 2 | 2 | 2 | 2 | 4 | JVM |
| bm25-tuned | 1 | 1 | 1 | 1 | 1 | 1 | 1 | JVM |
| bm25-rm3 | 1 | 1 | 2 | 2 | 1 | 2 | 2 | JVM |
| rr-bge-reranker-base | 91 | 95 | 92 | 85 | 85 | 86 | 86 | MPS |
| rr-minilm-ce | 15 | 15 | 14 | 14 | 14 | 14 | 14 | MPS |
| rr-bge-large | 252 | 255 | 254 | 235 | 233 | 234 | 233 | MPS |
| rr-e5-large | 264 | 258 | 244 | 239 | 236 | 240 | 239 | MPS |
| rr-minilm-bi | 16 | 14 | 14 | 14 | 14 | 14 | 14 | MPS |

Per `make_runs.py` call: lexical 11-15 s wall with a warm index (pyserini import about 6 s, index
open under 1.1 s; 1000 hits per query, 4 threads); neural 588-647 s wall per view, 71 min for all
seven (bm25 first stage 2 s, passage text for about 9,700 candidates 0.4 s, model loads 0.1-2 s).
First use: about 1.5 min for the 2.17 GB index download. CPU fallback, for scale: the MiniLM
cross-encoder took 205 s for 43,000 pairs (6 threads) versus about 15 s for 9,700 pairs on MPS.
