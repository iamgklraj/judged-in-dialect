# Analysis plan amendment 3: p01 (Judged in Dialect), 2026-10-19

Drafted on 2026-10-19 by Claude for the sole author, who adopted it on 2026-10-19 at about
23:30 EDT. It was timestamped (`shared/ops/timestamp.sh`) the same night, before any amended run
started and before any RQ1 confirmatory output was opened.

It amends `docs/plan.md` as amended by `preregistration-amendment-2026-10-16.md` (amendment 1)
and `preregistration-amendment-2-2026-10-17.md` (amendment 2), with their implementation notes. It
changes one rule, how a reply cut off at the output-token cap is parsed, and adds one
sensitivity analysis. Nothing else changes.

## 0. What had been seen before this amendment

- **Earlier disclosures:** those of amendments 1 and 2, their notes and the erratum, including
  the RQ2 headline line seen on 2026-10-16 (amendment 1 implementation notes).
- **RQ1 (v2, M1, M2, P2):** no output of any run. Only data-quality files were read:
  `judge_stats.csv`, `parse_paths.csv` and the parse audit below.
- **Human meaning check:** no label. The author is labelling, and no label has been loaded.
- **The parse audit:** it showed counts and reply shapes with every digit masked. It read the
  labels only to find where the parsed number sits in each reply, and wrote and displayed none.

## 1. What the parse audit found

The audit is `scripts/parse_audit.py` (`make parse-audit`), run on 2026-10-19 over the six judged
runs. It matched each judgment to its cached reply and to the server's stop reason, and every
judgment matched (`unmatched` = 0).
- `results/parse-audit/20261019T154134Z`: the first run, on the four RQ1 runs, without the cache.
- `results/parse-audit/20261020T001428Z`: all six runs, with the cache. All counts below come
  from its `parse_audit.csv` and `cutoff_contexts.csv`.

The UMBRELA prompt asks for "##final score: N" without reasoning, and amendment 1 caps output at
64 tokens (gpt-oss 20B: 1,024). Two judges often reason step by step instead, and the server
stops them at the cap before they give a final score. Amendment 1's fallback rule accepts a
reply with exactly one distinct number from 0 to 3. On these cut-off replies it reads a number
from the unfinished reasoning.

**Phi-4 14B**
- In v2, M1, M2, RQ2 and RQ2-null, every reply parsed by the fallback rule had been cut off: 4,086, 2,712,
  1,605, 4,120 and 4,496 replies.
- The parsed number is a step index ("### Step [N]"). The ten commonest contexts cover 4,010 of
  the 4,086 v2 replies, and 3,967 of those end in such a heading. The pattern is the same in the
  other runs.

**Llama 3.1 8B (v2)**
- 12,106 of its 12,506 fallback parses had been cut off.
- The parsed number is UMBRELA's intent-match sub-score ("…likely intent of the query): [N]"),
  not the final score. The ten commonest contexts cover 12,076 replies, and 11,890 of them are
  intent sub-scores.

**Not affected**
- Gemma 3 12B, Qwen 2.5 14B and gpt-oss 20B: no UMBRELA reply was cut off.
- Cut-off replies that do contain "##final score: N" are read correctly; there are 79 in v2 for Phi-4.
- P2: its cut-off replies open with the score, as P2's "Answer:" format asks (Phi-4 1,381 replies
  and Qwen 2,595). The exceptions are 81 Qwen replies.

## 2. The change

1. **Rule.** It applies to every judge, prompt and condition. A reply that the server stopped at
   the output-token cap (stop reason `length`) keeps its parsed label only if:
   a. the label came from an explicit final-score marker: amendment 1's JSON-key, "final score"
      or UMBRELA "O:" pattern, whose last match equals the label; or
   b. the reply opens with the label.
2. **Retry.** Otherwise the reply is a parse failure (status `cut_off`) and takes amendment 1's
   single retry. The cut-off reply stays in the conversation as the assistant's turn, followed by
   the unchanged reminder: "Reply with only the final score in the format: ##final score: <0, 1, 2
   or 3>". If the retry also fails, the label is missing, and amendment 1 §3's bounds apply (the
   missing label set to the original-query label, then to 0, then to 3).
3. **Unchanged.**
   - Prompts, models and decoding (temperature 0, seed 0).
   - The output caps.
   - The parser for replies that finished.
   - The number of retries and the reminder.

   Every first attempt is therefore the same request as before and is answered from the cache.
   Only the retries are new.

**Why a retry rather than a larger cap:** amendment 1 registered both the cap and the retry. The
retry is already the plan's remedy for a reply without a readable final score, and it leaves the
cap and the first attempts as registered.

## 3. Analyses

- **Confirmatory.** All analyses of amendments 1 and 2 (RQ1, its secondary experiments, RQ2 and
  RQ3) use the amended runs: `full-rq1-v2-a3`, `full-rq1-m1-a3`, `full-rq1-m2-a3`,
  `full-rq1-p2-a3`, `full-rq2-a3` and `full-rq2-null-a3`. Each is its registered config with
  `judge.cutoff_rule=true` (`make full-a3`).
- **Sensitivity, pre-specified.** The same analyses on the as-registered runs. For each
  contrast, report whether the conclusions agree: the BH decision and the TOST classification
  are the same (amendment 2 §2's definition).
- **Reported.**
  - Per run, judge and condition: the cut-off replies, how many the rule rejected, how many the
    retry recovered, and how many labels are still missing.
  - The parse-audit tables.
  - If more than 2% of a judge's labels are still missing (plan.md G1), that judge's results are
    flagged and shown with amendment 1 §3's bounds.

## 4. Compute (estimate)

- The rule rejects replies from 15,099 distinct prompts across the six runs
  (`cutoff_rejected_prompts.csv`). The largest groups are 4,756 Llama prompts and 1,733 Phi-4
  prompts in v2. The true number may be lower, because a prompt repeated across runs is sent once
  and then answered from the cache.
- Each retry is a short reply, so the six runs should take a few GPU hours. The runs record the
  exact counts and times. They run in the shared GPU queue after the p03 PDNC jobs.

## 5. Integrity

- **How the rule was chosen:** only from reply shapes and stop reasons, which are counts and
  digit-masked text, before any outcome of an affected run was seen. It is applied to all six
  runs alike.
- **The registered files:** amendments 1 and 2, their notes and their timestamps are unchanged.
  This amendment is a new file.
- **The code:**
  - `judge.cutoff_accepts`;
  - `CachedRunner(cutoff_rule=..., cutoff_check=...)`, off by default, so the as-registered runs
    still reproduce;
  - `judgments.jsonl` now records each reply's stop reason;
  - the tests are in `tests/test_cutoff_rule.py`.

  The implementation notes give the files' SHA-256 fingerprints.
