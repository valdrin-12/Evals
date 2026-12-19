"""Small helpers shared by all graders."""


def make_result(passed, reasoning, score=None):
    """Build the dictionary every grader returns.

    The score is 1.0 for a pass and 0.0 for a fail, unless the grader gives
    its own (for example the LLM judge can give a partial score like 0.5).
    """
    if score is None:
        score = 1.0 if passed else 0.0
    return {"passed": passed, "score": score, "reasoning": reasoning}


def as_list(value):
    """Turn a single value into a list, so test files can write "391" or ["391", "391.0"]."""
    if isinstance(value, list):
        return value
    return [value]
