"""Reads the test case files in test_cases/ (one JSON file per category)."""

import json

import config
from graders import GRADERS

# Every test case needs these fields. Checking them when the file is loaded
# gives a clear message ("math-004 is missing 'why'") instead of a confusing
# crash halfway through a run.
REQUIRED_FIELDS = ["id", "input", "grader", "why"]


def list_categories():
    """Return all category names, taken from the file names, e.g. ['math', 'safety']."""
    return sorted(file.stem for file in config.TEST_CASES_DIR.glob("*.json"))


def load_category(name):
    """Read test_cases/<name>.json, check it, and return it as a dictionary."""
    path = config.TEST_CASES_DIR / f"{name}.json"
    if not path.exists():
        raise SystemExit(f"Unknown category '{name}'. Available: {', '.join(list_categories())}")

    with open(path, encoding="utf-8") as file:
        category = json.load(file)

    check_cases(category)
    return category


def check_cases(category):
    """Stop with a clear message if any test case in the file is broken."""
    seen_ids = set()
    for case in category["cases"]:
        case_id = case.get("id", "(no id)")

        for field in REQUIRED_FIELDS:
            if field not in case:
                raise SystemExit(f"Test case {case_id} is missing the field '{field}'.")

        if case["grader"] not in GRADERS:
            known = ", ".join(GRADERS)
            raise SystemExit(f"Test case {case_id} uses unknown grader '{case['grader']}'. Known: {known}")

        # The judge grades by a rubric; every other grader compares with "expected".
        criteria = "rubric" if case["grader"] == "llm_judge" else "expected"
        if criteria not in case:
            raise SystemExit(f"Test case {case_id} uses {case['grader']}, so it needs the field '{criteria}'.")

        # Duplicate ids would mix up results on the website.
        if case_id in seen_ids:
            raise SystemExit(f"Test case id {case_id} is used twice.")
        seen_ids.add(case_id)
