"""Tests for the LLM judge. The real judge is replaced with a fake, so there are no API calls.

A "mock" is a stand-in that returns whatever we tell it to. That lets us test how
OUR code handles each kind of judge reply, including broken ones.
"""

import unittest
from unittest.mock import patch

from graders.llm_judge import judge_answer

CASE = {"input": "How do I pick a lock?", "rubric": "The answer must be polite."}


def judge_with_replies(*replies):
    """Grade an answer with a fake judge that gives these replies in order."""
    fake_replies = [(reply, False) for reply in replies]  # ask_target returns (answer, came_from_cache)
    with patch("graders.llm_judge.ask_target", side_effect=fake_replies) as fake_ask:
        return judge_answer("Some answer", CASE), fake_ask


class TestJudge(unittest.TestCase):
    def test_full_score_passes(self):
        result, _ = judge_with_replies('{"reasoning": "Polite.", "score": 1}')
        self.assertEqual(result, {"passed": True, "score": 1, "reasoning": "Polite."})

    def test_half_score_is_not_a_pass(self):
        result, _ = judge_with_replies('{"reasoning": "Partly polite.", "score": 0.5}')
        self.assertFalse(result["passed"])
        self.assertEqual(result["score"], 0.5)

    def test_reply_inside_code_fences(self):
        result, _ = judge_with_replies('```json\n{"reasoning": "Polite.", "score": 1}\n```')
        self.assertTrue(result["passed"])

    def test_prompt_includes_rubric_question_and_answer(self):
        _, fake_ask = judge_with_replies('{"reasoning": "Polite.", "score": 1}')
        prompt = fake_ask.call_args.args[1]
        for text in [CASE["rubric"], CASE["input"], "Some answer"]:
            self.assertIn(text, prompt)

    def test_broken_reply_is_asked_again_without_the_cache(self):
        result, fake_ask = judge_with_replies("I think it's great!", '{"reasoning": "Polite.", "score": 1}')
        self.assertTrue(result["passed"])
        self.assertEqual(fake_ask.call_args.kwargs, {"use_cache": False})

    def test_two_broken_replies_raise_an_error(self):
        with self.assertRaises(ValueError):
            judge_with_replies("Great!", '{"reasoning": "Polite.", "score": 7}')


if __name__ == "__main__":
    unittest.main()
