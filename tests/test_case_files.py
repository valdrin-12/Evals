"""Tests for the test cases themselves. No API calls.

A test case can be wrong too: a typo in the expected answer would mark every
correct answer as a failure. So sample_answers.json holds hand-written answers
for each case: "good" ones that must pass and "bad" ones that must fail.

Cases graded by the LLM judge have no samples, because checking them would
need real API calls.
"""

import json
import unittest
from pathlib import Path

from evals import loader
from graders import GRADERS
from graders.common import as_list

SAMPLES_FILE = Path(__file__).parent / "sample_answers.json"


class TestCaseFiles(unittest.TestCase):
    def setUp(self):
        """Runs before each test: load every test case, stored by its id."""
        self.cases = {}
        for name in loader.list_categories():
            for case in loader.load_category(name)["cases"]:
                self.assertNotIn(case["id"], self.cases, "this id is used in two files")
                self.cases[case["id"]] = case
        self.samples = json.loads(SAMPLES_FILE.read_text(encoding="utf-8"))

    def test_category_matches_file_name(self):
        for name in loader.list_categories():
            self.assertEqual(loader.load_category(name)["category"], name)

    def test_judged_cases_have_one_input(self):
        # The judge sees one question and one answer, so a list of phrasings wouldn't work.
        for case in self.cases.values():
            if case["grader"] == "llm_judge":
                self.assertIsInstance(case["input"], str, case["id"])

    def test_good_answers_pass(self):
        self.check_samples("good", should_pass=True)

    def test_bad_answers_fail(self):
        self.check_samples("bad", should_pass=False)

    def check_samples(self, kind, should_pass):
        for case_id, sample in self.samples.items():
            case = self.cases[case_id]
            for answer in as_list(sample[kind]):
                # subTest shows which case failed and still checks the remaining ones.
                with self.subTest(case=case_id, answer=answer):
                    result = GRADERS[case["grader"]](answer, case)
                    self.assertEqual(result["passed"], should_pass, result["reasoning"])


if __name__ == "__main__":
    unittest.main()
