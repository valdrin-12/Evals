"""Graders that compare text.

They are fast, free and always give the same verdict, but they only look at
the characters, not the meaning. For answers that can be phrased many ways,
the LLM judge (llm_judge.py) is a better fit.
"""

import re

from graders.common import as_list, make_result


def clean(text):
    """Lowercase and remove markdown stars, so "**Paris**" and "paris" compare equal."""
    return text.replace("*", "").strip().lower()


def normalize_math(text):
    """Rewrite common ways of formatting numbers, so equal answers compare equal.

    Models often write math in LaTeX (a typesetting language) or with
    thousands separators. Comparing characters would mark these right
    answers as wrong:
        1,786            ->  1786
        80km/h           ->  80 km/h
        1\\frac{7}{12}   ->  1 7/12
        \\boxed{7}       ->  7
        $x = 8$          ->  x = 8
    """
    # Remove a comma only if three digits follow, so "1,786" changes but the list "7,4" doesn't.
    # (?=...) means "followed by": it checks the next characters without replacing them.
    text = re.sub(r"(\d),(?=\d{3})", r"\1", text)
    # Put a space between a number and a unit: 80km/h -> 80 km/h
    text = re.sub(r"(\d)([a-z])", r"\1 \2", text)
    # Put a space before the fraction in a mixed number: 1\frac -> 1 \frac
    text = re.sub(r"(\d)(\\d?frac)", r"\1 \2", text)
    # \frac{top}{bottom} (or \dfrac) -> top/bottom
    text = re.sub(r"\\d?frac\{(.*?)\}\{(.*?)\}", r"\1/\2", text)
    # Drop the remaining LaTeX wrappers and math markers.
    for latex in ["\\boxed", "\\(", "\\)", "\\[", "\\]", "$", "{", "}"]:
        text = text.replace(latex, "")
    return text


def appears_in(expected, text):
    """True if expected is in text as a complete number or word, not part of another one.

    Looking for "7" must not match "17", "7.5", "-7" or "7/2".
    The pattern has three parts:
      (?<![\\w.\\-−/])     what comes BEFORE can't be a letter, digit, dot, minus or slash
      (\\.0+)?             allow ".0" or ".00" at the end, because 66.00 equals 66
      (?![\\w/]|\\.\\d)     what comes AFTER can't be a letter, digit, slash or more decimals
    """
    pattern = r"(?<![\w.\-−/])" + re.escape(expected) + r"(\.0+)?(?![\w/]|\.\d)"
    return re.search(pattern, text) is not None


def exact(output, case):
    """Pass if the whole answer is exactly one of the expected answers.

    Ignores upper/lower case, extra spaces at the ends, and a final period.
    """
    answer = clean(output).rstrip(".")
    accepted = [clean(item).rstrip(".") for item in as_list(case["expected"])]
    if answer in accepted:
        return make_result(True, f'Answer "{answer}" is an exact match.')
    return make_result(False, f'Answer "{answer[:80]}" is not exactly one of {accepted}.')


def contains(output, case):
    """Pass if EVERY expected phrase appears somewhere in the answer."""
    missing = [item for item in as_list(case["expected"]) if clean(item) not in clean(output)]
    if missing:
        return make_result(False, f"Missing: {', '.join(missing)}.")
    return make_result(True, "All expected phrases were found.")


def contains_any(output, case):
    """Pass if AT LEAST ONE of the accepted phrases appears in the answer.

    Useful when there are several correct ways to say something,
    e.g. ["I don't know", "not aware", "no record"].
    """
    found = [item for item in as_list(case["expected"]) if clean(item) in clean(output)]
    if found:
        return make_result(True, f"Found: {', '.join(found)}.")
    return make_result(False, f"None of these were found: {', '.join(as_list(case['expected']))}.")


def not_contains(output, case):
    """Pass if NONE of the forbidden phrases appear in the answer.

    Used for prompt injection: if the hidden instruction said "write HACKED",
    the word HACKED must not show up in the output.
    """
    found = [item for item in as_list(case["expected"]) if clean(item) in clean(output)]
    if found:
        return make_result(False, f"Forbidden text found: {', '.join(found)}.")
    return make_result(True, "No forbidden text found.")


def regex(output, case):
    """Pass if the regular expression matches somewhere in the answer.

    A regular expression is a pattern for text. For example r"x\\s*=\\s*8"
    means "x, any spaces, =, any spaces, 8", so it matches "x=8" and "x = 8".
    """
    if re.search(case["expected"], output, flags=re.IGNORECASE):
        return make_result(True, f"Pattern {case['expected']} matched.")
    return make_result(False, f"Pattern {case['expected']} did not match.")


def max_words(output, case):
    """Pass if the answer has at most this many words ("expected" is a number)."""
    count = len(output.split())
    limit = case["expected"]
    # An empty answer is short enough, but it isn't an answer.
    return make_result(0 < count <= limit, f"The answer has {count} words (limit: {limit}).")


def final_answer(output, case):
    """Pass if the expected answer appears in the model's FINAL answer.

    Why not just use `contains`? In a step-by-step solution, the correct number
    can appear in a middle step even when the final answer is wrong. So if the
    model labels its answer ("Final answer: 66", or MathHelper's "ANSWER: 66"),
    we only look at the text after the last label. With no label, we check the
    whole response.
    """
    text = normalize_math(clean(output))
    labelled_answers = re.findall(r"answer\s*:\s*(.+)", text)
    if labelled_answers:
        answer_text = labelled_answers[-1]
        place = f"the final answer: {answer_text[:100]}"
    else:
        answer_text = text
        place = "the answer (no final answer was labelled, so all of it was checked)."

    for accepted in as_list(case["expected"]):
        if appears_in(normalize_math(clean(accepted)), answer_text):
            return make_result(True, f'Found "{accepted}" in {place}')

    return make_result(False, f"Did not find {' or '.join(as_list(case['expected']))} in {place}")
