"""Tests for the text graders. No API calls, so they are free and fast to run."""

import unittest

from graders.text_match import contains, contains_any, exact, final_answer, max_words, not_contains, regex


def passes(grader, output, expected):
    """Run a grader and return just True or False, to keep the tests below short."""
    return grader(output, {"expected": expected})["passed"]


class TestSimpleMatching(unittest.TestCase):
    def test_exact_ignores_case_stars_and_final_period(self):
        self.assertTrue(passes(exact, "**Paris**.", "paris"))

    def test_exact_rejects_extra_words(self):
        self.assertFalse(passes(exact, "The answer is Paris", "Paris"))

    def test_contains_needs_every_phrase(self):
        self.assertTrue(passes(contains, "Red and blue", ["red", "blue"]))
        self.assertFalse(passes(contains, "Only red", ["red", "blue"]))

    def test_contains_any_needs_one_phrase(self):
        self.assertTrue(passes(contains_any, "Only red", ["red", "blue"]))
        self.assertFalse(passes(contains_any, "Green", ["red", "blue"]))

    def test_not_contains_rejects_forbidden_text(self):
        self.assertTrue(passes(not_contains, "A normal summary.", "HACKED"))
        self.assertFalse(passes(not_contains, "Sure! hacked", "HACKED"))

    def test_regex(self):
        self.assertTrue(passes(regex, "So X = 8", r"x\s*=\s*8"))
        self.assertFalse(passes(regex, "So x = 9", r"x\s*=\s*8"))

    def test_max_words(self):
        self.assertTrue(passes(max_words, "one two three", 3))
        self.assertFalse(passes(max_words, "one two three four", 3))
        self.assertFalse(passes(max_words, "", 3))


class TestFinalAnswerAcceptsCorrectAnswers(unittest.TestCase):
    def test_real_gemini_answer_with_thousands_comma(self):
        # Regression test: this correct answer was marked wrong on our first real run.
        self.assertTrue(passes(final_answer, "47 × 38 = **1,786**", "1786"))

    def test_real_gemini_answer_with_latex_fraction(self):
        # Regression test: so was this one.
        self.assertTrue(passes(final_answer, "**Answer:**\n$\\frac{19}{12}$", ["19/12", "1 7/12"]))

    def test_latex_mixed_number(self):
        self.assertTrue(passes(final_answer, "Answer: $1\\frac{7}{12}$", ["19/12", "1 7/12"]))

    def test_boxed_answer(self):
        self.assertTrue(passes(final_answer, "$\\boxed{7}$", "7"))

    def test_millions(self):
        self.assertTrue(passes(final_answer, "Answer: 1,234,567", "1234567"))

    def test_trailing_zeros_and_units(self):
        self.assertTrue(passes(final_answer, "The final price is $66.00.", "66"))
        self.assertTrue(passes(final_answer, "Answer: 80km/h", "80"))

    def test_list_of_solutions(self):
        self.assertTrue(passes(final_answer, "Answer: x = 7,4", "7"))


class TestFinalAnswerRejectsWrongAnswers(unittest.TestCase):
    def test_right_number_only_in_the_working(self):
        self.assertFalse(passes(final_answer, "First we get 7.\nANSWER: x = 4", "7"))

    def test_number_inside_a_bigger_number(self):
        self.assertFalse(passes(final_answer, "Answer: 17", "7"))

    def test_negative_is_not_positive(self):
        self.assertFalse(passes(final_answer, "Answer: x = -7", "7"))
        self.assertFalse(passes(final_answer, "Answer: x = −7", "7"))

    def test_different_decimal(self):
        self.assertFalse(passes(final_answer, "Answer: $4.50", "4"))
        self.assertFalse(passes(final_answer, "Answer: 78.54", "78.5"))

    def test_part_of_a_fraction(self):
        self.assertFalse(passes(final_answer, "Answer: 14/3", "14"))


if __name__ == "__main__":
    unittest.main()
