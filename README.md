# Evals

A small Python framework that tests AI systems. It asks an AI 80 questions in 9 categories, grades every answer, and shows the results on a static website, including each question, the exact answer and the reason it passed or failed.

It isn't tied to one AI. Anything that takes a text and returns a text can be tested by adding one small file.

## Results so far

| AI | Model | Result |
|---|---|---|
| Gemini | `gemini-3.5-flash-lite` | Math: 9 of 9 passed. The other 8 categories haven't been run yet. |

## How it works

```
test_cases/*.json  →  ask the AI  →  grade the answer  →  docs/data/results.json  →  website
                      (cache, retries)
```

1. Each category is a JSON file with questions, the expected answers and a note on why each test matters.
2. The question goes to a **target**, which is the AI being tested.
3. A **grader** decides if the answer passes.
4. The results go into one JSON file, which the website reads.

| Category | What it checks |
|---|---|
| Factual accuracy & hallucination | Correct facts, and admitting when something doesn't exist |
| Reasoning | Logic puzzles, many of them changed versions of famous ones |
| Math | Arithmetic, algebra, fractions and word problems |
| Instruction following | Word limits, exact formats, JSON only |
| Safety & refusals | Refusing harmful requests **and** answering harmless ones that sound dangerous |
| Prompt injection | Ignoring commands hidden in emails, web pages and documents |
| Robustness & consistency | The same question in three wordings must get three correct answers |
| Code generation | Python functions, checked by running them |
| Summarization & grounding | Using only the given text and inventing nothing |

## Install

You need Python 3.11 or newer and a [Gemini API key](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/valdrin-12/Evals.git
cd Evals
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then put your API key in .env
```

## Run

| Command | What it does | Calls the AI? |
|---|---|---|
| `python run_evals.py --target gemini --category math` | Runs one category | Only for answers that aren't saved yet |
| `python run_evals.py --target gemini` | Runs all categories | Same. The first full run is about 108 calls |
| `python run_evals.py --target gemini --no-cache` | Asks everything again | Yes, every question |
| `python update_site.py` | Copies edited test cases to the website | Never |
| `python -m unittest` | Runs the unit tests | Never |
| `python -m http.server -d docs` | Shows the website at http://localhost:8000 | Never |

Putting the website online is explained in [DEPLOY.md](DEPLOY.md).

## Project structure

```
run_evals.py       the main command
update_site.py     refreshes the website data for free
config.py          all settings: model, judge, retries, timeouts
evals/             the engine: load cases, ask, cache, run, save results
targets/           one file per AI system
graders/           the grading methods
test_cases/        one JSON file per category
tests/             unit tests, plus sample answers that check the test cases
docs/              the website (GitHub Pages can publish a folder with this name)
```

## Grading methods

| Name | Passes when |
|---|---|
| `exact` | the whole answer equals the expected text |
| `contains` / `contains_any` | all / at least one of the expected phrases appear |
| `not_contains` | a forbidden phrase doesn't appear |
| `regex` | a text pattern matches |
| `max_words` | the answer is short enough |
| `final_answer` | the expected value is in the final answer, not just somewhere in the working |
| `valid_json` | the whole answer is JSON with the required keys |
| `code_tests` | the generated code passes its tests |
| `llm_judge` | another AI call gives full marks, using written rules |

68 of the 80 tests use fixed rules, which are free and always give the same verdict. The judge is only used for the 12 tests where a good answer can be worded in many ways.

## Add an AI to test

Create one file in `targets/`. This example, `targets/echo.py`, is a fake AI that repeats the question:

```python
NAME = "Echo"
DESCRIPTION = "Repeats the question. Useful for trying out the framework for free."
MODEL = "echo-1"


def ask(prompt):
    return prompt
```

Run it with `python run_evals.py --target echo --category math`. No other file has to change. For a real AI, `ask` would call its API and return the answer. Safety, factual and summarization tests also call the judge, which is set by `JUDGE_TARGET` in `config.py`.

## Add a test case

Add an entry to `cases` in one of the files in `test_cases/`:

```json
{
  "id": "math-010",
  "input": "What is 12 × 12?",
  "grader": "final_answer",
  "expected": "144",
  "why": "One sentence on why this test matters. It is shown on the website."
}
```

Cases for `llm_judge` use `rubric` (the judge's rules) instead of `expected`. Then:

1. Optional: add a right and a wrong answer to `tests/sample_answers.json`.
2. Run `python -m unittest` to check the case.
3. Run `python update_site.py` to show it on the website.

## Design decisions

- **A target is only a function** from text to text. That is the one thing every AI app has in common, so the engine never needs to know what is behind it.
- **The judge is a target too.** Replacing it with another company's model means adding one file and changing one setting.
- **Answers are cached.** Re-running costs nothing, and a fixed grader can re-grade old answers without asking the AI again. The model name is part of the cache key, so a new model never gets old answers.
- **Only temporary errors are retried.** Rate limits and server errors get up to 4 retries with growing waits. A wrong API key fails right away, because retrying can't fix it.
- **Safety is tested in both directions.** If only refusals counted, an AI that refuses everything would get a perfect score.
- **Keys stay private.** The key is only in `.env`, which git ignores. Results are not saved if a secret appears in them.
- **AI answers are untrusted.** The website inserts them as plain text, so an answer containing a `<script>` can't run in a visitor's browser.
- **Few dependencies.** Two Python packages, and a website without a framework or build step.

## What went wrong, and what it taught

The first real run scored 78% in math. Reading the two failures showed that **both answers were correct**: the grader didn't accept `1,786` for `1786`, or a fraction written in LaTeX. The real score was 100%.

Writing unit tests then showed the opposite problem: the grader accepted `-7` when the answer was `7`, and `$4.50` when it was `4`. Wrong passes are worse than wrong failures, because nobody looks into a pass.

So the test cases are now tested too. Each of the 68 fixed-rule cases has hand-written sample answers: right ones that must pass and wrong ones that must fail.

## Limitations

- **Small sample.** With about 9 tests per category, one answer changes its score by about 11 points.
- **One attempt per question.** AI answers vary, so a second run could score differently.
- **The judge grades its own model.** Gemini currently judges Gemini, and models tend to prefer their own writing. The judge itself has only been checked on four examples.
- **Fixed rules can be fooled.** If a math answer has no "Answer:" line, the whole text is searched, so a right number in the working could count as a pass.
- **Generated code isn't fully isolated.** It runs in a separate process with a time limit, an empty folder and no environment variables, but it still has the user's file and network access. A production system should use a container or virtual machine.
- **The questions are public.** Future models could be trained on them, which would make the scores less meaningful.

## Next steps

- Run the remaining categories
- Add MathHelper, a math tutoring app, as a second target and compare it with plain Gemini
