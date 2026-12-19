"""Grader that checks whether the answer is valid JSON.

Programs often feed a model's answer straight into other code. If the model
adds "Sure, here is your JSON:" before it, that code crashes. So this grader
is strict on purpose: the WHOLE answer must be JSON, with nothing around it.
"""

import json

from graders.common import as_list, make_result


def valid_json(output, case):
    """Pass if the whole answer is valid JSON and has the required keys.

    "expected" in the test case is the list of keys the JSON object must have.
    """
    try:
        data = json.loads(output)
    except json.JSONDecodeError as error:
        return make_result(False, f"Not valid JSON: {error}.")

    if not isinstance(data, dict):
        return make_result(False, "Valid JSON, but not an object with keys.")

    missing = [key for key in as_list(case["expected"]) if key not in data]
    if missing:
        return make_result(False, f"Valid JSON, but these keys are missing: {', '.join(missing)}.")
    return make_result(True, "Valid JSON with all required keys.")
