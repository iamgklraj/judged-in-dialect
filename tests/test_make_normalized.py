"""Offline tests of scripts/make_normalized.py, the query normalization of experiment M2 (analysis plan
amendment 2): the cleaning rules, the written files, resuming, and the pipeline reading them as the
M2 inputs. MockLLM only; no model calls."""

import importlib.util
import json
from pathlib import Path

import pytest
import yaml
from researchkit import Completion, LLMError, MockLLM

from p01_dialect_llm_judges import cli, data, synthetic

PROJECT = Path(__file__).resolve().parents[1]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


mn = _script("make_normalized")


# ---------------------------------------------------------------- cleaning (amendment 2, M2)

@pytest.mark.parametrize("raw, expected", [
    ("Who is Robert Gray?", "Who is Robert Gray?"),
    ("\n\n   Who is Robert Gray?  \nThe query was missing its verb.", "Who is Robert Gray?"),    # first non-empty line
    ('"who is robert gray"', "who is robert gray"),                                          # surrounding quotes
    ("'who is robert gray'", "who is robert gray"),
    ("“who is robert gray”", "who is robert gray"),
    ("‘who is robert gray’", "who is robert gray"),
    ("\"'who is robert gray'\"", "who is robert gray"),                                      # nested pairs
    ('  " who is robert gray "  ', "who is robert gray"),
    ("parents' rights in texas", "parents' rights in texas"),                                # no surrounding pair
    ("'til when is the store open", "'til when is the store open"),
    ('"who is robert gray', '"who is robert gray'),                                          # unbalanced: kept
    ('"who" is robert gray "really"', 'who" is robert gray "really'),                        # the rule is literal
    ("who  is\trobert   gray", "who is robert gray"),                                        # whitespace runs
    ("Query: who is robert gray", "Query: who is robert gray"),                              # labels are not rules
    ("", ""), ("   \n \n", ""), ('""', ""), ("“ ”", ""), (None, ""),
])
def test_clean_reply(raw, expected):
    assert mn.clean_reply(raw) == expected


def test_an_empty_reply_keeps_the_input_text():
    assert mn.normalized_text("", "who robert gray") == ("who robert gray", True)
    assert mn.normalized_text('""', "who robert gray") == ("who robert gray", True)
    assert mn.normalized_text("\n\n", "who robert gray") == ("who robert gray", True)
    assert mn.normalized_text("Who is Robert Gray?", "who robert gray") == ("Who is Robert Gray?", False)
    rec = mn.record({"kind": "variety", "qid": "q1", "view": "aave", "text": "who robert gray"}, "  ", "stop", "m")
    assert rec["normalized"] == "who robert gray" and rec["empty_reply"] and rec["unchanged"] and rec["identical"]
    rec = mn.record({"kind": "original", "qid": "q1", "view": "sae", "text": "who is robert gray"},
                    "Who is Robert Gray", "stop", "m")
    assert rec["unchanged"] and not rec["identical"] and not rec["empty_reply"]      # case-insensitive tokens
    rec = mn.record({"kind": "original", "qid": "q1", "view": "sae", "text": "who is robert gray"},
                    "Who is Robert Gray?", "length", "m")
    assert not rec["unchanged"] and rec["stop_reason"] == "length"                   # "?" is a token


# ---------------------------------------------------------------- the script on a fixture

QUERIES = {"q1": "who is robert gray", "q2": "cost of interior concrete flooring", "q3": "define visceral?"}
VARIANTS = {   # view -> {qid: text}; q3 is unchanged by aave, and indian = aave for q1
    "aave": {"q1": "who robert gray", "q2": "cost of interior concretes flooring", "q3": "define visceral?"},
    "indian": {"q1": "who robert gray", "q2": "the cost of interior concretes flooring", "q3": "define the visceral?"},
    "feat:zero_plural": {"q1": "who is robert grays", "q2": "cost of interior concrete floorings", "q3": "define visceral?"},
}
CONTROLS = [{"qid": "q1", "view": "ctrl:aave", "text": "who's robert gray", "source": "rule:contraction"},
            {"qid": "q1", "view": "ctrl:indian", "text": "who's robert gray", "source": "rule:contraction"},
            {"qid": "q2", "view": "ctrl:aave", "text": "the cost of interior concrete flooring", "source": "rule:add_the"},
            {"qid": "q2", "view": "ctrl:indian", "text": "price of interior concrete flooring", "source": "paraphrase"},
            {"qid": "q3", "view": "ctrl:indian", "text": "definition of visceral?", "source": "rule:definition"}]
CONTROLS += [{"qid": q, "view": "null", "text": t + "?", "source": "null:add_question_mark"} for q, t in QUERIES.items()]
REPLIES = {   # input text -> the mock normalizer's reply
    "who robert gray": '"who is robert gray"',
    "cost of interior concretes flooring": "cost of interior concrete flooring\n(plural fixed)",
    "the cost of interior concretes flooring": "",                                # empty: keeps the input
    "define the visceral?": "Query: define visceral?",
    "who's robert gray": "who's robert gray",
}


def write_fixture(d: Path) -> Path:
    d.mkdir(parents=True, exist_ok=True)
    data.write_tsv_map(d / "queries.tsv", QUERIES)
    rows = [{"qid": q, "view": v, "text": t, "features": ["f"] if v != "feat:zero_plural" else ["zero_plural"]}
            for v, m in VARIANTS.items() for q, t in m.items()]
    (d / "variants_multivalue.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    (d / "controls.jsonl").write_text("".join(json.dumps(r) + "\n" for r in CONTROLS), encoding="utf-8")
    return d


class Normalizer(MockLLM):
    """Answers from REPLIES (else returns the query), records each request and its settings, and
    fails with LLMError after ``fail_after`` calls when set."""

    def __init__(self, replies=None, fail_after=None):
        super().__init__(model="mock-normalizer")
        self.replies, self.fail_after, self.settings = dict(replies or REPLIES), fail_after, []

    def complete(self, messages, **kw):
        if self.fail_after is not None and len(self.calls) >= self.fail_after:
            raise LLMError("ollama went away")
        self.calls.append(messages)
        self.settings.append(kw)
        query = messages[-1]["content"].split("\n\nQuery: ", 1)[1]
        return [Completion(text=self.replies.get(query, query), model=self.model, stop_reason="stop")]


def _jsonl(path: Path) -> list:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_writes_the_m2_inputs_records_and_manifest(tmp_path):
    d = write_fixture(tmp_path / "dl")
    llm = Normalizer()
    s = mn.make_normalized(d, llm, log=lambda *_: None)
    out = d / "normalized"
    sent = [m[-1]["content"].split("\n\nQuery: ", 1)[1] for m in llm.calls]
    # one call per distinct text: originals, variety rewrites and ctrl controls; never feat:* or null;
    # an unchanged rewrite (q3 aave) and a repeated text (q1 aave = indian; q1's two controls) share one
    expected = (set(QUERIES.values()) | {t for v in ("aave", "indian") for t in VARIANTS[v].values()}
                | {r["text"] for r in CONTROLS if r["view"].startswith("ctrl:")})
    assert sorted(sent) == sorted(expected) and len(sent) == len(set(sent)) == s["sent"] == 11
    assert all(kw == {"temperature": 0.0, "max_tokens": 64, "seed": 0} for kw in llm.settings)
    assert all(m[0] == {"role": "system", "content": mn.NORMALIZE_SYSTEM} for m in llm.calls)

    assert data.read_tsv_map(out / "queries.tsv") == QUERIES                      # the mock leaves originals alone
    var = {(r["qid"], r["view"]): r for r in _jsonl(out / "variants_multivalue.jsonl")}
    assert set(var) == {(q, v) for v in ("aave", "indian") for q in QUERIES}       # no feat:* views
    assert var[("q1", "aave")]["text"] == var[("q1", "indian")]["text"] == "who is robert gray"   # quotes stripped
    assert var[("q2", "aave")]["text"] == "cost of interior concrete flooring"                  # first line only
    assert var[("q2", "indian")]["text"] == "the cost of interior concretes flooring"           # empty: the input
    assert var[("q3", "indian")]["text"] == "Query: define visceral?"                           # kept, but counted
    assert var[("q3", "aave")]["text"] == "define visceral?" and var[("q1", "aave")]["features"] == ["f"]
    assert var[("q2", "indian")]["input_text"] == VARIANTS["indian"]["q2"]
    ctrl = {(r["qid"], r["view"]): r for r in _jsonl(out / "controls.jsonl")}
    assert set(ctrl) == {(r["qid"], r["view"]) for r in CONTROLS if r["view"].startswith("ctrl:")}   # no null
    assert ctrl[("q2", "ctrl:indian")]["source"] == "paraphrase"

    recs = {(r["qid"], r["view"]): r for r in _jsonl(out / "normalization.jsonl")}
    assert len(recs) == 3 + 6 + 5 and {r["kind"] for r in recs.values()} == {"original", "variety", "control"}
    r = recs[("q2", "indian")]
    assert (r["text"], r["normalized"], r["empty_reply"], r["unchanged"], r["raw"]) == (
        VARIANTS["indian"]["q2"], VARIANTS["indian"]["q2"], True, True, "")
    r = recs[("q1", "aave")]
    assert (r["normalized"], r["unchanged"], r["identical"], r["empty_reply"]) == ("who is robert gray", False,
                                                                                    False, False)
    assert recs[("q1", "sae")]["unchanged"] and recs[("q1", "sae")]["identical"]
    assert all(r["model"] == mn.NORMALIZE_SPEC and r["settings"] == mn.settings_id() for r in recs.values())

    man = json.loads((out / "manifest.json").read_text())
    assert man["counts"]["variety"] == {"texts": 6, "distinct_inputs": 5, "unchanged": 2, "identical": 2,
                                        "empty_reply": 1}               # q3 aave (left alone), q2 indian (empty)
    assert man["counts"]["original"]["unchanged"] == 3 and man["counts"]["control"]["texts"] == 5
    assert man["diagnostics"] == {"distinct_texts": 11, "multi_line_replies": 1, "labelled_replies": 1,
                                  "truncated_replies": 0, "empty_replies": 1}
    assert man["template"] == mn.NORMALIZE_TEMPLATE and man["varieties"] == ["aave", "indian"]
    assert set(man["inputs"]) == {"queries", "variants", "controls"} and len(man["inputs"]["controls"]["sha256"]) == 64


def test_resumes_after_an_interruption_and_redoes_only_changed_inputs(tmp_path):
    d = write_fixture(tmp_path / "dl")
    out = d / "normalized"
    with pytest.raises(LLMError):
        mn.make_normalized(d, Normalizer(fail_after=4), log=lambda *_: None)
    assert len(_jsonl(out / "normalization.jsonl")) >= 4                      # kept as the texts were done
    assert not (out / "queries.tsv").exists() and not (out / "controls.jsonl").exists()   # nothing partial
    with (out / "normalization.jsonl").open("a", encoding="utf-8") as f:
        f.write('{"kind": "variety", "qid": "q9", "vi')                          # a line cut short
    llm = Normalizer()
    s = mn.make_normalized(d, llm, log=lambda *_: None)
    assert s["sent"] == 11 - 4 == len(llm.calls)                                 # only the texts not done before
    full = {f: (out / f).read_bytes() for f in ("queries.tsv", "variants_multivalue.jsonl", "controls.jsonl",
                                                 "normalization.jsonl")}

    fresh = tmp_path / "fresh"
    mn.make_normalized(write_fixture(tmp_path / "dl2"), Normalizer(), out=fresh, log=lambda *_: None)
    assert all((fresh / f).read_bytes() == b for f, b in full.items())         # the same as one clean run

    again = Normalizer()
    assert mn.make_normalized(d, again, log=lambda *_: None)["sent"] == 0 and not again.calls
    assert all((out / f).read_bytes() == b for f, b in full.items())

    rows = _jsonl(d / "controls.jsonl")                                          # a control is chosen again
    rows[3]["text"] = "interior concrete flooring price"
    (d / "controls.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    llm = Normalizer()
    mn.make_normalized(d, llm, log=lambda *_: None)
    assert [m[-1]["content"].rsplit("Query: ", 1)[1] for m in llm.calls] == ["interior concrete flooring price"]
    ctrl = {(r["qid"], r["view"]): r["text"] for r in _jsonl(out / "controls.jsonl")}
    assert ctrl[("q2", "ctrl:indian")] == "interior concrete flooring price"


def test_limit_needs_another_out_and_inputs_must_exist(tmp_path):
    d = write_fixture(tmp_path / "dl")
    with pytest.raises(SystemExit):
        mn.make_normalized(d, Normalizer(), limit=1, log=lambda *_: None)
    s = mn.make_normalized(d, Normalizer(), limit=1, out=tmp_path / "smoke", log=lambda *_: None)
    assert data.read_tsv_map(tmp_path / "smoke" / "queries.tsv") == {"q1": QUERIES["q1"]} and s["texts"] == 1 + 2 + 2
    (d / "controls.jsonl").unlink()
    with pytest.raises(SystemExit, match="make controls"):
        mn.make_normalized(d, Normalizer(), log=lambda *_: None)


# ---------------------------------------------------------------- the pipeline reads them as M2

def test_the_m2_config_judges_the_normalized_files(tmp_path):
    """configs/full_rq1_m2.yaml on a files-based synthetic collection: the run judges the normalized
    texts under the view names of the inputs, every (qid, view) of them, including a rewrite whose
    normalized text equals the normalized original (same prompt, same label: a shift of 0)."""
    coll = synthetic.make_synthetic_collection(6, 6, 0, seed=0)
    d = tmp_path / "dl"
    d.mkdir()
    data.write_tsv_map(d / "queries.tsv", coll.queries)
    data.write_qrels(d / "qrels.txt", coll.qrels)
    data.write_tsv_map(d / "passages.tsv", coll.docs)
    cfg = yaml.safe_load((PROJECT / "configs" / "full_rq1_m2.yaml").read_text(encoding="utf-8"))
    varieties = [v["name"] for v in cfg["varieties"]]
    rows, ctrl, back = [], [], {}
    for i, (q, t) in enumerate(coll.queries.items()):
        for k, v in enumerate(varieties):
            text = f"{t} {v}-ish" if (i + k) % 3 else t                      # some rewrites are unchanged
            rows.append({"qid": q, "view": v, "text": text, "features": []})
            if text != t:
                ctrl.append({"qid": q, "view": f"ctrl:{v}", "text": f"so {t}", "source": "rule:x"})
                if i % 2 == 0:
                    back[text] = t                                           # normalized back to the original
    (d / "variants_multivalue.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    (d / "controls.jsonl").write_text("".join(json.dumps(r) + "\n" for r in ctrl + [
        {"qid": q, "view": "null", "text": t + "?"} for q, t in coll.queries.items()]), encoding="utf-8")
    mn.make_normalized(d, Normalizer(replies=back), log=lambda *_: None)

    norm = d / "normalized"
    cfg["data"].update(queries=str(norm / "queries.tsv"), qrels=str(d / "qrels.txt"), docs=str(d / "passages.tsv"))
    for v in cfg["varieties"]:
        v["path"] = str(norm / "variants_multivalue.jsonl")
    cfg["controls"]["path"] = str(norm / "controls.jsonl")
    cfg["judges"] = [{"name": j["name"], "spec": "mock", "mock": {"noise": 0.2, "seed": 1}} for j in cfg["judges"]]
    cfg["judge"].update(prompt_file=str(PROJECT / cfg["judge"]["prompt_file"]), workers=1, progress_every=0)
    cfg["evaluation"].update(n_boot=20, n_perm=20)
    cfg.update(results_dir=str(tmp_path / "results"), llm_cache=str(tmp_path / "cache.sqlite"))
    (tmp_path / "m2.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    assert cli.main(["run", "--config", str(tmp_path / "m2.yaml"), "--quiet"]) == 0
    run = next((tmp_path / "results" / cfg["name"]).iterdir())

    texts = {(r["qid"], r["view"]): r["text"] for r in _jsonl(run / "variants.jsonl") if r["kept"]}
    recs = {(r["qid"], r["view"]): r["normalized"] for r in _jsonl(norm / "normalization.jsonl")}
    assert texts == recs                                     # the run judged exactly the normalized texts
    judged = _jsonl(run / "judgments.jsonl")
    pairs = [(r["qid"], r["docid"]) for r in _jsonl(run / "pairs.jsonl")]
    assert {r["view"] for r in judged} == {"sae", *varieties, *(f"ctrl:{v}" for v in varieties)}   # no null
    lab = {(r["judge"], r["qid"], r["docid"], r["view"]): r["label"] for r in judged}
    rewrites = {(r["qid"], r["view"]): r["text"] for r in rows}
    collapsed = [(q, v) for (q, v), t in texts.items() if v in varieties and t == texts[(q, "sae")]
                 and rewrites[(q, v)] != coll.queries[q]]
    assert collapsed                                         # rewrites normalized back to the original ...
    for j in (x["name"] for x in cfg["judges"]):
        for q, v in collapsed:                               # ... are judged, with the original's labels
            for qq, doc in pairs:
                if qq == q:
                    assert (j, q, doc, v) in lab and lab[(j, q, doc, v)] == lab[(j, q, doc, "sae")]
