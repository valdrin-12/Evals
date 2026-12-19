"""Builds and saves the results file the website reads (docs/data/results.json).

Shape of the file:
{
  "updated_at": "...",
  "categories": { "math": { everything from test_cases/math.json } },
  "targets": {
    "gemini": {
      "name": "...", "description": "...", "model": "...", "summary": {...},
      "categories": { "math": { "run_at": "...", "judge": "...", "summary": {...}, "cases": [...] } }
    }
  }
}
"""

import json
import os
from datetime import datetime, timezone

import config
from evals import loader
from evals.ask import load_target


def load():
    """Read the existing results, or start fresh if there are none yet."""
    if not config.RESULTS_FILE.exists():
        return {"categories": {}, "targets": {}}
    with open(config.RESULTS_FILE, encoding="utf-8") as file:
        return json.load(file)


def add_test_cases(results):
    """Copy every category with all its test cases into the results.

    This lets the website show tests that haven't been run yet, and it
    only has to load this one file.
    """
    results["categories"] = {name: loader.load_category(name) for name in loader.list_categories()}


def update(results, target_name, target, category, case_results):
    """Store one category's results for one target.

    Everything else in the file stays as it was, so running MathHelper
    doesn't erase Gemini's results, and running one category doesn't
    erase the others.
    """
    if target_name not in results["targets"]:
        results["targets"][target_name] = {"categories": {}}
    target_results = results["targets"][target_name]

    target_results["name"] = target.NAME
    target_results["description"] = target.DESCRIPTION
    target_results["model"] = target.MODEL
    target_results["categories"][category["category"]] = {
        "run_at": now(),
        "judge": judge_model(category),
        "summary": summarize(case_results),
        "cases": case_results,
    }

    # Recalculate the target's overall score from all of its categories.
    all_cases = []
    for category_results in target_results["categories"].values():
        all_cases.extend(category_results["cases"])
    target_results["summary"] = summarize(all_cases)

    results["updated_at"] = now()


def judge_model(category):
    """Return the judge's model name if this category uses the LLM judge, otherwise None.

    A score from a judge only means something if you know who the judge was,
    so the website shows it next to the results.
    """
    graders_used = [case["grader"] for case in category["cases"]]
    if "llm_judge" in graders_used:
        return load_target(config.JUDGE_TARGET).MODEL
    return None


def summarize(case_results):
    """Count passes, failures and errors for a list of case results."""
    total = len(case_results)
    passed = sum(1 for result in case_results if result["passed"])
    errors = sum(1 for result in case_results if result["error"])
    pass_rate = round(passed / total, 3) if total else 0
    return {"passed": passed, "total": total, "errors": errors, "pass_rate": pass_rate}


def save(results):
    """Write the results file, after checking it contains no secrets."""
    text = json.dumps(results, indent=2, ensure_ascii=False)
    check_for_secrets(text)
    config.RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    config.RESULTS_FILE.write_text(text, encoding="utf-8")


def check_for_secrets(text):
    """Refuse to save if a secret from .env appears anywhere in the results.

    The results file is published on the website, so this is a last safety
    net: even if an error message somehow contained an API key, it would
    never reach the internet.
    """
    for name in config.SECRET_NAMES:
        value = os.getenv(name)
        if value and value in text:
            raise SystemExit(f"Refusing to save: the value of {name} appears in the results. Nothing was written.")


def now():
    """The current time as readable text, in UTC so it's the same everywhere."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
