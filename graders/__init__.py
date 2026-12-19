"""All grading methods, listed by the name used in the test case files ("grader": "contains").

Every grader has the same shape:

    grader(output, case) -> {"passed": True/False, "score": 0.0-1.0, "reasoning": "..."}

Because they all look the same, the runner can call any of them without
special cases. Adding a grader = write the function, then add one line below.
"""

from graders.code_tests import run_code_tests
from graders.json_check import valid_json
from graders.llm_judge import judge_answer
from graders.text_match import contains, contains_any, exact, final_answer, max_words, not_contains, regex

GRADERS = {
    "exact": exact,
    "contains": contains,
    "contains_any": contains_any,
    "not_contains": not_contains,
    "regex": regex,
    "max_words": max_words,
    "final_answer": final_answer,
    "valid_json": valid_json,
    "code_tests": run_code_tests,
    "llm_judge": judge_answer,
}
