"""Tests for the results file. They write to a temporary folder, never to the real file."""

import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from evals import loader, results

# SimpleNamespace is a quick way to make an object with a few values, like a tiny fake target.
FAKE_TARGET = SimpleNamespace(NAME="Fake", DESCRIPTION="A fake target.", MODEL="fake-1")
PASSED = {"id": "math-001", "passed": True, "error": None}
FAILED = {"id": "math-002", "passed": False, "error": None}


class TestResults(unittest.TestCase):
    def test_all_categories_are_included_before_any_run(self):
        data = {"categories": {}, "targets": {}}
        results.add_test_cases(data)
        self.assertEqual(list(data["categories"]), loader.list_categories())

    def test_running_one_target_keeps_the_other(self):
        data = {"categories": {}, "targets": {}}
        math = loader.load_category("math")
        results.update(data, "first", FAKE_TARGET, math, [PASSED, FAILED])
        results.update(data, "second", FAKE_TARGET, math, [PASSED])
        self.assertEqual(data["targets"]["first"]["summary"]["pass_rate"], 0.5)
        self.assertEqual(data["targets"]["second"]["summary"]["pass_rate"], 1.0)

    def test_file_with_a_secret_is_never_written(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "results.json"
            with patch("config.RESULTS_FILE", file), patch.dict(os.environ, {"GEMINI_API_KEY": "my-secret-key"}):
                with self.assertRaises(SystemExit):
                    results.save({"output": "oops: my-secret-key"})
            self.assertFalse(file.exists())


if __name__ == "__main__":
    unittest.main()
