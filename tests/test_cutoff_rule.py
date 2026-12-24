"""Amendment 3's cut-off rule: a reply stopped at the output-token cap keeps its parsed label only
if the label came from an explicit final-score marker or opens the reply; otherwise the reply
takes the pre-registered retry. The reply shapes are the masked ones in the parse audit
(results/parse-audit/20261020T000439Z, cutoff_contexts.csv). No model calls."""

import pytest
from researchkit import Completion, MockLLM

from p01_dialect_llm_judges import judge
from p01_dialect_llm_judges.judge import CachedRunner, Request


@pytest.mark.parametrize("reply, value, ok", [
    # Phi-4 under UMBRELA: the only number is the step index of reasoning cut off at the cap.
    ("### Step 1: Consider the intent of the query, which asks about", 1, False),
    ("To evaluate, follow the specified steps: ### Step 1: Consider", 1, False),
    # Llama under UMBRELA: the "intent match" sub-score, before the final score was reached.
    ("Measure how well the content matches a likely intent of the query): 2 The passage", 2, False),
    ("here are the scores: M: 2 T:", 2, False),
    # Explicit final-score markers stand, even when the reply ran on past them.
    ("##final score: 2 The passage provides a clear", 2, True),
    ("M: 1 T: 2 O: 2 The passage", 2, True),
    ('{"final_score": 3, "reason": "the passage', 3, True),
    # P2's "Answer:" format: the reply opens with the label.
    ("2 The passage partly answers the query because", 2, True),
    ("**3** The passage fully answers", 3, True),
    # A marker that disagrees with the parsed value does not vouch for it.
    ("##final score: 1 but the step 2", 2, False),
])
def test_cutoff_accepts(reply, value, ok):
    assert judge.cutoff_accepts(reply, value) is ok


class CutThenAnswer(MockLLM):
    """First reply stops at the cap after "### Step 1"; the retry gives the final score."""

    def __init__(self, retry_text="##final score: 2", retry_stop="stop"):
        super().__init__()
        self.retry_text, self.retry_stop = retry_text, retry_stop

    def complete(self, messages, **kw):
        self.calls.append(messages)
        if len(messages) == 1:
            return [Completion(text="### Step 1: Consider the intent of the query", model="mock",
                               stop_reason="length")]
        return [Completion(text=self.retry_text, model="mock", stop_reason=self.retry_stop)]


def _run(llm, **kw):
    runner = CachedRunner(llm, "j", judge.parse_label_result, judge.LABEL_REMINDER, parse_retries=1,
                          cutoff_check=judge.cutoff_accepts, **kw)
    return runner.run([Request("k", [{"role": "user", "content": "prompt"}])])["k"]


def test_off_by_default_keeps_the_as_registered_parse():
    res = _run(CutThenAnswer())
    assert (res["value"], res["status"], res["attempts"]) == (1, "fallback", 1)


def test_a_rejected_cut_off_reply_takes_the_registered_retry():
    llm = CutThenAnswer()
    res = _run(llm, cutoff_rule=True)
    assert (res["value"], res["status"], res["attempts"], res["stop_reason"]) == (2, "ok", 2, "stop")
    assert llm.calls[1][-2] == {"role": "assistant", "content": "### Step 1: Consider the intent of the query"}
    assert llm.calls[1][-1] == {"role": "user", "content": judge.LABEL_REMINDER}


def test_a_retry_that_is_cut_off_again_is_a_failure():
    res = _run(CutThenAnswer(retry_text="Let me think: Step 1 again", retry_stop="length"), cutoff_rule=True)
    assert (res["value"], res["status"], res["attempts"]) == (None, "cut_off", 2)


def test_replies_that_finished_are_untouched():
    class Finished(MockLLM):
        def complete(self, messages, **kw):
            self.calls.append(messages)
            return [Completion(text="Step 1 shows it is relevant", model="mock", stop_reason="stop")]

    res = _run(Finished(), cutoff_rule=True)
    assert (res["value"], res["status"], res["attempts"]) == (1, "fallback", 1)
