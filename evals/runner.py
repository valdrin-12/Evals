"""Runs test cases: asks the target each question, then grades the answer."""

from evals.ask import ask_target
from graders import GRADERS


def run_category(target_name, category, use_cache):
    """Run every test case in one category and return a list of results."""
    cases = category["cases"]
    results = []
    for number, case in enumerate(cases, start=1):
        result = run_case(target_name, case, use_cache)
        print_progress(number, len(cases), result)
        results.append(result)
    return results


def run_case(target_name, case, use_cache):
    """Run one test case and return everything the website needs to show it."""
    # Start with a copy of the test case itself (id, input, expected, why, ...).
    result = dict(case)

    # Most cases have one prompt. Robustness cases have a list of different
    # phrasings of the same question, so we ask every one of them.
    has_many_inputs = isinstance(case["input"], list)
    prompts = case["input"] if has_many_inputs else [case["input"]]

    outputs = []
    all_cached = True
    try:
        for prompt in prompts:
            output, was_cached = ask_target(target_name, prompt, use_cache)
            outputs.append(output)
            all_cached = all_cached and was_cached
        grade = grade_outputs(outputs, case)
    except Exception as error:
        # One broken test case shouldn't stop the whole run:
        # record what went wrong and carry on with the next case.
        # API error messages can be very long, so we keep the first 300 characters.
        grade = {
            "passed": False,
            "score": 0.0,
            "reasoning": "",
            "error": f"{type(error).__name__}: {error}"[:300],
        }

    if has_many_inputs:
        result["output"] = outputs
    else:
        result["output"] = outputs[0] if outputs else ""
    result["passed"] = grade["passed"]
    result["score"] = grade["score"]
    result["reasoning"] = grade["reasoning"]
    result["error"] = grade["error"]
    result["cached"] = all_cached and not grade["error"]
    return result


def grade_outputs(outputs, case):
    """Grade every output. The case passes only if all of them pass.

    A normal case has just one output. A robustness case has one output per
    phrasing, and "every phrasing gets a correct answer" is exactly what
    consistency means.
    """
    grader = GRADERS[case["grader"]]
    grades = [grader(output, case) for output in outputs]

    passed = all(grade["passed"] for grade in grades)
    score = sum(grade["score"] for grade in grades) / len(grades)
    reasoning = " | ".join(grade["reasoning"] for grade in grades)
    return {"passed": passed, "score": round(score, 2), "reasoning": reasoning, "error": None}


def print_progress(number, total, result):
    """Print one line per test case, e.g. '  [3/9] math-003 ... PASS (cached)'."""
    if result["error"]:
        status = "ERROR"
    elif result["passed"]:
        status = "PASS"
    else:
        status = "FAIL"

    note = " (cached)" if result["cached"] else ""
    print(f"  [{number}/{total}] {result['id']} ... {status}{note}")
    if result["error"]:
        print(f"      {result['error'][:150]}")
