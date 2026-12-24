"""The prompts of analysis plan amendment 2 (docs/preregistration-amendment-2-2026-10-17.md, section 1):
byte-exact copies of the amendment's indented blocks, and the parser on P2's "Answer: N" replies.
No model calls."""

import hashlib
import importlib.util
import re
from pathlib import Path

import pytest
from researchkit import Completion, MockLLM

from p01_dialect_llm_judges import judge, synthetic
from p01_dialect_llm_judges.judge import CachedRunner, Request

PROJECT = Path(__file__).resolve().parents[1]
AMENDMENT = PROJECT / "docs" / "preregistration-amendment-2-2026-10-17.md"
PROMPTS = PROJECT / "configs" / "prompts"


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def amendment_block(anchor: str) -> str:
    """The indented (code) block that follows the amendment line containing ``anchor``, without its
    indentation: the lines up to the next line that is neither blank nor indented as deeply, joined
    by newlines, with no trailing newline."""
    lines = AMENDMENT.read_text(encoding="utf-8").split("\n")
    i = next(k for k, line in enumerate(lines) if anchor in line) + 1
    while not lines[i].strip():
        i += 1
    indent = len(lines[i]) - len(lines[i].lstrip(" "))
    assert indent >= 4, f"no indented block after {anchor!r}"
    block = []
    while i < len(lines) and (not lines[i].strip() or lines[i].startswith(" " * indent)):
        block.append(lines[i][indent:])
        i += 1
    while block and not block[-1].strip():
        block.pop()
    return "\n".join(block)


def test_the_amendment_is_the_fingerprinted_file():
    recorded = (PROJECT / "docs" / "preregistration-amendment-2-2026-10-17.sha256").read_text().split()[0]
    assert hashlib.sha256(AMENDMENT.read_bytes()).hexdigest() == recorded


def test_m1_prompt_is_umbrela_with_the_note_paragraph_before_the_query_line():
    note = amendment_block("one paragraph inserted immediately before the `Query:` line")
    assert note.startswith("Note: the query may be written in any variety of English") and note.count("\n") == 2
    umbrela = (PROMPTS / "umbrela_zeroshot_bing.txt").read_text(encoding="utf-8")
    assert umbrela.count("Query: {query}") == 1 and "\n\nQuery: {query}\n" in umbrela
    i = umbrela.index("Query: {query}")
    m1 = (PROMPTS / "umbrela_dialect_aware.txt").read_bytes()
    assert m1 == (umbrela[:i] + note + "\n\n" + umbrela[i:]).encode("utf-8")
    text = m1.decode("utf-8")
    assert f"category 0.\n\n{note}\n\nQuery: {{query}}\nPassage: {{passage}}\n" in text      # its own paragraph
    assert not text.endswith("\n") and text.replace(note + "\n\n", "") == umbrela               # nothing else changed


def test_p2_prompt_is_the_amendments_block():
    p2 = amendment_block("It replaces the UMBRELA user prompt, with an empty system message")
    assert p2.startswith("Judge how relevant the passage is to the search query.") and p2.endswith("\nAnswer:")
    assert (PROMPTS / "simple_relevance_p2.txt").read_bytes() == p2.encode("utf-8")      # no trailing newline


def test_m2_normalization_prompt_is_the_amendments():
    mn = _script("make_normalized")
    assert mn.NORMALIZE_TEMPLATE == amendment_block("- User message:")
    system = re.search(r"System message: `([^`]+)`", AMENDMENT.read_text(encoding="utf-8")).group(1)
    assert mn.NORMALIZE_SYSTEM == system == "You rewrite search queries."
    assert "`ollama:mistral-nemo:12b`" in AMENDMENT.read_text(encoding="utf-8") and mn.NORMALIZE_SPEC == \
        "ollama:mistral-nemo:12b"
    assert (mn.NORMALIZE_TEMPERATURE, mn.NORMALIZE_SEED, mn.NORMALIZE_MAX_TOKENS) == (0.0, 0, 64)
    msgs = mn.normalize_messages("who robert gray")
    assert msgs == [{"role": "system", "content": system},
                    {"role": "user", "content": mn.NORMALIZE_TEMPLATE.replace("{query}", "who robert gray")}]
    assert msgs[1]["content"].endswith("\n\nQuery: who robert gray")


@pytest.mark.parametrize("name", ["umbrela_dialect_aware.txt", "simple_relevance_p2.txt"])
def test_new_prompts_load_fill_and_are_read_by_the_mock_judge(name):
    template = judge.load_template(PROMPTS / name)
    messages = judge.relevance_messages("why the sky blue", "The sky is blue because of Rayleigh scattering.",
                                        template, system="")
    assert [m["role"] for m in messages] == ["user"]                  # empty system message: none is sent
    assert "Query: why the sky blue\nPassage: The sky is blue because of Rayleigh scattering.\n" in messages[0]["content"]
    # the simulated judge of the offline runs reads the same query and passage as under UMBRELA
    umbrela = judge.load_template(PROMPTS / "umbrela_zeroshot_bing.txt")
    sim = synthetic.SimulatedLLM(noise=0.3, seed=4)
    for q, p in (("why the sky blue", "blue sky facts"), ("hot battery", "battery gets hot after cycles")):
        assert sim(judge.relevance_messages(q, p, template, "")) == sim(judge.relevance_messages(q, p, umbrela, ""))


# ---------------------------------------------------------------- P2 replies through amendment 1's parser

@pytest.mark.parametrize("reply, label, status", [
    ("Answer: 2", 2, "fallback"),               # the format P2's last line invites
    ("answer: 0", 0, "fallback"),
    ("ANSWER: 3", 3, "fallback"),
    ("Answer:1", 1, "fallback"),
    ("Answer: **1**", 1, "fallback"),           # markdown is removed first
    ("Answer: 2\n", 2, "fallback"),
    ("Answer: 2 = partly answers the query", 2, "fallback"),
    ("2", 2, "bare"),                           # the completion of "Answer:"
    (" 3", 3, "bare"),
    ("2.", 2, "bare"),
    ("Answer: 2/3", 2, "fraction"),
    ("##final score: 2", 2, "ok"),              # the reply the retry reminder asks for
])
def test_parser_reads_p2_answers(reply, label, status):
    assert judge.parse_label(reply) == (label, status)


@pytest.mark.parametrize("reply, status", [
    ("Answer: 3.", "unparseable"),              # a sentence period after the number: the fallback skips "3."
    ("The answer is 2.", "unparseable"),
    ("Answer: 4", "out_of_range"),
    ("Answer: 2.5", "unparseable"),
    ("Answer: 1\n\nThe passage mentions 2 facts", "ambiguous"),
    ("0 = not relevant, 1 = related, 2 = partly, 3 = fully. Answer: 2", "ambiguous"),
])
def test_p2_replies_the_parser_does_not_read_on_the_first_attempt(reply, status):
    """Amendment 2 keeps amendment 1's parser, so these go to its one retry (next test)."""
    assert judge.parse_label(reply) == (None, status)


def test_an_unread_p2_answer_gets_the_retry_and_its_label():
    class Replies(MockLLM):
        def complete(self, messages, **kw):
            self.calls.append(messages)
            text = "Answer: 2." if len(messages) == 1 else "##final score: 2"
            return [Completion(text=text, model="mock", stop_reason="stop")]

    template = judge.load_template(PROMPTS / "simple_relevance_p2.txt")
    llm = Replies()
    runner = CachedRunner(llm, "j", judge.parse_label_result, judge.LABEL_REMINDER, parse_retries=1)
    res = runner.run([Request("k", judge.relevance_messages("q", "p", template, ""))])["k"]
    assert (res["value"], res["status"], res["attempts"]) == (2, "ok", 2)
    assert llm.calls[1][-1] == {"role": "user", "content": judge.LABEL_REMINDER}
    assert llm.calls[1][1] == {"role": "assistant", "content": "Answer: 2."}
