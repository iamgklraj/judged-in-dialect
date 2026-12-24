"""Command line: ``python -m p01_dialect_llm_judges.cli run --config configs/<name>.yaml [key=value ...]``.

Overrides use researchkit's dotted syntax, e.g. ``name=dl20 data.dataset=msmarco-passage/trec-dl-2020
judge.workers=2``. Outputs go to ``<results_dir>/<name>/<UTC timestamp>/`` through
``researchkit.RunDir``, which also records the resolved config, git commit, and environment.
Run from the project folder (the Makefile does): relative paths in configs resolve there.
"""

import argparse
import logging
import sys
from pathlib import Path

from researchkit import RunDir, load_config

from . import pipeline


def main(argv: "list[str] | None" = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m p01_dialect_llm_judges.cli",
                                 description="Audit LLM relevance and nugget judges for English-variety bias.")
    sub = ap.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run", help="run the pipeline described by a YAML config")
    r.add_argument("--config", required=True, type=Path, help="e.g. configs/smoke.yaml")
    r.add_argument("overrides", nargs="*", help="key.sub=value overrides applied on top of the config")
    r.add_argument("--quiet", action="store_true", help="only warnings on stderr")
    args = ap.parse_args(argv)

    logging.basicConfig(level=logging.WARNING if args.quiet else logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s", stream=sys.stderr)
    logging.getLogger("httpx").setLevel(logging.WARNING)       # one INFO line per model call is noise
    cfg = load_config(args.config, args.overrides)
    run_dir = RunDir(cfg.get("results_dir", "results"), cfg.get("name") or args.config.stem, config=cfg)
    summary = pipeline.run(cfg, run_dir)

    print(f"run dir: {run_dir.path}")
    if summary.get("simulated"):
        print("simulated run: synthetic data and/or mock judges -- tests the pipeline, not real judges")
    for key, value in summary.get("headline", {}).items():
        shown = ", ".join(f"{k}={v}" for k, v in list(value.items())[:6])
        print(f"{key}: {shown}{' ...' if len(value) > 6 else ''}")
    print(f"elapsed: {summary['elapsed_s']} s; {len(summary['outputs'])} files; see summary.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
