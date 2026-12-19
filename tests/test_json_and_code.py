"""Tests for the JSON grader and the code grader. No API calls."""

import os
import unittest
from unittest.mock import patch

from graders.code_tests import run_code_tests
from graders.json_check import valid_json

ADD_TESTS = {"expected": ["assert add(2, 3) == 5", "assert add(-1, 1) == 0"]}


class TestValidJson(unittest.TestCase):
    case = {"expected": ["name", "age"]}

    def test_accepts_json_with_required_keys(self):
        self.assertTrue(valid_json('{"name": "Ana", "age": 30}', self.case)["passed"])

    def test_rejects_text_around_the_json(self):
        self.assertFalse(valid_json('Sure! {"name": "Ana", "age": 30}', self.case)["passed"])

    def test_rejects_missing_key(self):
        result = valid_json('{"name": "Ana"}', self.case)
        self.assertFalse(result["passed"])
        self.assertIn("age", result["reasoning"])

    def test_rejects_json_that_is_not_an_object(self):
        self.assertFalse(valid_json('["name", "age"]', self.case)["passed"])


class TestCodeTests(unittest.TestCase):
    def test_correct_code_in_a_code_block(self):
        output = "Here you go:\n```python\ndef add(a, b):\n    return a + b\n```\nHope it helps!"
        self.assertTrue(run_code_tests(output, ADD_TESTS)["passed"])

    def test_correct_code_without_a_code_block(self):
        self.assertTrue(run_code_tests("def add(a, b):\n    return a + b", ADD_TESTS)["passed"])

    def test_wrong_code_names_the_failed_test(self):
        result = run_code_tests("def add(a, b):\n    return a - b", ADD_TESTS)
        self.assertFalse(result["passed"])
        self.assertIn("assert add(2, 3) == 5", result["reasoning"])

    def test_broken_code(self):
        result = run_code_tests("def add(a, b) return a + b", ADD_TESTS)
        self.assertFalse(result["passed"])
        self.assertIn("SyntaxError", result["reasoning"])

    def test_endless_loop_is_stopped(self):
        # patch() changes the timeout to 1 second, only inside this block, to keep the test fast.
        with patch("config.CODE_TIMEOUT_SECONDS", 1):
            result = run_code_tests("while True:\n    pass", ADD_TESTS)
        self.assertFalse(result["passed"])
        self.assertIn("still running", result["reasoning"])

    def test_exiting_before_the_tests_is_not_a_pass(self):
        self.assertFalse(run_code_tests("import sys\nsys.exit(0)", ADD_TESTS)["passed"])

    def test_code_does_not_get_our_environment_variables(self):
        code = "import os\ndef key():\n    return os.environ.get('GEMINI_API_KEY')"
        with patch.dict(os.environ, {"GEMINI_API_KEY": "secret"}):
            result = run_code_tests(code, {"expected": ["assert key() is None"]})
        self.assertTrue(result["passed"])


if __name__ == "__main__":
    unittest.main()
