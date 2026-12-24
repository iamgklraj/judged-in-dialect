# Amendment 3: how it was implemented (p01), 2026-10-19

Written on 2026-10-19 at about 20:30 EDT, with `preregistration-amendment-3-2026-10-19.md`, which the
author adopted at about 23:30 EDT. No amended run had started, and no RQ1 output had been opened.

## Code

- **`judge.cutoff_accepts(text, value)`** decides whether a label parsed from a cut-off reply
  stands.
  - It strips mark-up as `parse_label` does.
  - It accepts the label if the last match of `_JSON_KEY`, `_FINAL` or `_OVERALL` equals it, or
    if the reply opens with it (`^\W*(\d+)(?![\w.])`).
- **`CachedRunner`** gets `cutoff_rule` (default `False`) and `cutoff_check`.
  - When both are set and a reply's stop reason is `length`, a label that `cutoff_check` rejects
    becomes `(None, "cut_off")`.
  - That reply then takes the existing retry: the reply is appended as the assistant turn,
    followed by `LABEL_REMINDER`.
  - With the rule off, behaviour is byte-identical to before.
- **`pipeline._judge_relevance`** passes `cutoff_check=judge.cutoff_accepts`. Only the relevance
  judges use it; the nugget runners don't.
  - `JUDGE_DEFAULTS["cutoff_rule"] = False`.
  - `cutoff_rule` is a runner key, so it can be set in the `judge:` section, per judge, or on the
    command line.
- **`judgments.jsonl`** now has a `stop_reason` field for every judgment. Earlier runs lack it,
  and `scripts/parse_audit.py --cache` recovers it from the cache.
- **Make targets:** `full-v2-a3`, `full-m1-a3`, `full-m2-a3`, `full-p2-a3`, `full-rq2-a3`,
  `full-rq2-null-a3`, and `full-a3` for all six.
  - Each runs the registered config with `judge.cutoff_rule=true` and a new run name.
  - The configs themselves are unchanged.
- **`scripts/parse_audit.py --cache`** also counts the replies the rule rejects (`cutoff_rejected`)
  and their distinct prompts (`cutoff_rejected_prompts.csv`).
  - `results/parse-audit/20261020T001428Z` holds these counts.
  - It supersedes `20261020T000439Z`, which has the same counts without the two new columns.

## Tests

- `tests/test_cutoff_rule.py`, 14 tests:
  - every reply shape found in the audit;
  - the rule off by default;
  - a rejected cut-off reply that the retry recovers;
  - a retry that is cut off again and stays a failure;
  - finished replies left untouched.
- The parse-audit smoke test in `tests/test_scripts.py` also checks the new columns.
- `make test`: 241 passed. No test calls a model.

## Expected behaviour of the amended runs

- **First attempts:** every one is the same request as before (same messages, model, temperature,
  seed and cap), so it is answered from `.cache/p01/llm.sqlite`.
- **Retries:** only the retries of rejected cut-off replies reach the GPU. The audit counts
  15,099 distinct prompts, and fewer are sent where runs share prompts.
- **Judges with no rejected reply:**
  - Gemma, Qwen (outside P2) and gpt-oss get labels identical to the as-registered runs.
  - So does Phi-4 in P2.

## Fingerprints at the time of writing

SHA-256, from `shasum -a 256`:

    c790a620def9bed93dc6cf7b25e2006e05ba9edbed2aac853bea58458ffa4564  docs/preregistration-amendment-3-2026-10-19.md
    7ba57f8ad737b2025ba94be822868c88fb787c8fa7869de9600b32a56c20cedc  src/p01_dialect_llm_judges/judge.py
    82d8ff57994b05eb155655a4c446ef7c2ec48564e6526662c2259cfb306ed0f2  src/p01_dialect_llm_judges/pipeline.py
    ef9ffbab9855337014ef75223035e6e10c79da310c14192d5e56e8ede1902477  scripts/parse_audit.py
    264667c14e26d6b4441a15f94a4581e7f4715048c2d21d8665d18cc45baec0ee  tests/test_cutoff_rule.py
    7454f6f8d59119cbfc73a959182975bd272320d656d3499cfebb4143bdd84757  tests/test_scripts.py
    1f0a4a168128094be5b0959a648dd47bdc443c20e83fa0d86d47dfc838fc01f9  Makefile
    8a6c1b19233d022860ca9ab94ce6cf7be7b3c5c6df9af43d785e518ba470e742  configs/full_rq1_v2.yaml
    eb0917c852e750b72d92ea9884a94885cafeb9c345c639d037cbd45304c76758  configs/full_rq1_m1.yaml
    1626ceccb65ce685398506bd74b1b955d8908772ee859b01c3b1a429a6bb8941  configs/full_rq1_m2.yaml
    f1c3955547d383a3d0037e7074be104a4a3b57badcb774da52b66521c222de74  configs/full_rq1_p2.yaml
    b123784328809201a8415949cc1cf74dd2b6517d024e051e6fb7f6844de2d33c  configs/full_rq2.yaml
    42b7e30b9ce4ed4d32689f687a7ea6a37b46bc3d2b4e4011d7c2e2a7a2c01730  configs/full_rq2_null.yaml

The amendment's fingerprint above is for the adopted version. It was recomputed after the
adoption date was filled in; the draft hashed differently. Both files' SHA-256 values are in
`.sha256` files beside them. The files and their copies in `docs/osf/` were timestamped before
the amended runs.
