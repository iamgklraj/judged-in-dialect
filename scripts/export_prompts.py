"""Write every prompt the study sends to a model into paper/prompts/, verbatim, for the appendix.

    python3 scripts/export_prompts.py [configs/default.yaml] [paper/prompts]

The texts come from the code and the config the runs use, so the appendix cannot drift from
what the models saw. Placeholders such as {query} are left in place.
"""

import importlib.util
import sys
from pathlib import Path

import yaml

from p01_dialect_llm_judges import controls as control_rules, filters, judge


def prompts(cfg: dict) -> dict:
    jcfg = cfg.get("judge") or {}
    out = {"judge_user.txt": judge.load_template(jcfg.get("prompt_file")),
           "judge_system.txt": jcfg.get("system", judge.DEFAULT_SYSTEM),
           "judge_reminder.txt": judge.LABEL_REMINDER,
           "filter_system.txt": filters.EQUIVALENCE_SYSTEM,
           "filter_user.txt": filters.EQUIVALENCE_TEMPLATE}
    # amendment 2: the informed-judge (M1) and second (P2) prompts, and the M2 normalizer
    for name, path in (("judge_user_m1.txt", "configs/prompts/umbrela_dialect_aware.txt"),
                       ("judge_user_p2.txt", "configs/prompts/simple_relevance_p2.txt")):
        if Path(path).exists():
            out[name] = Path(path).read_text(encoding="utf-8")
    normalized = Path(__file__).with_name("make_normalized.py")
    if normalized.exists():
        spec = importlib.util.spec_from_file_location("make_normalized", normalized)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out["normalize_system.txt"] = mod.NORMALIZE_SYSTEM
        out["normalize_user.txt"] = mod.NORMALIZE_TEMPLATE
    out["control_system.txt"] = control_rules.PARAPHRASE_SYSTEM      # OLMo 2 paraphrases (amendment 1)
    out["control_template.txt"] = control_rules.PARAPHRASE_TEMPLATE
    controls = Path(__file__).with_name("make_controls.py")
    if controls.exists():                       # the paraphrase prompt of the standard-English controls
        spec = importlib.util.spec_from_file_location("make_controls", controls)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for name in ("PARAPHRASE_SYSTEM", "PARAPHRASE_PROMPT", "PARAPHRASE_TEMPLATE"):
            if hasattr(mod, name):
                out[f"control_{name.split('_', 1)[1].lower()}.txt"] = getattr(mod, name)
    return out


def main(argv: list) -> int:
    cfg_path = Path(argv[1]) if len(argv) > 1 else Path("configs/default.yaml")
    out_dir = Path(argv[2]) if len(argv) > 2 else Path("paper/prompts")
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, text in prompts(yaml.safe_load(cfg_path.read_text(encoding="utf-8"))).items():
        (out_dir / name).write_text(text if text.endswith("\n") or not text else text + "\n", encoding="utf-8")
        print(f"wrote {out_dir / name} ({len(text)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
