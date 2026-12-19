"""Settings for the eval runner. Change values here instead of in the code.

This is a Python file (not JSON) so every setting can have a comment explaining it.
"""

from pathlib import Path

# --- Models -----------------------------------------------------------------

# The model the "gemini" target calls. Current model names are listed at
# https://ai.google.dev/gemini-api/docs/models
# Changing this automatically ignores old cached answers, because the model
# name is part of the cache key (see evals/cache.py).
GEMINI_MODEL = "gemini-3.5-flash-lite"

# We do NOT set a temperature (randomness). Google recommends the default for
# recent Gemini models, and lowering it can make them reason worse. Results stay
# reproducible because answers are cached, not because the model is deterministic.

# --- Judge --------------------------------------------------------------------

# Which target grades open-ended answers (see graders/llm_judge.py).
# Right now Gemini grades its own answers, which is a known bias: models tend to
# be kinder to their own writing. To use another judge, add a file to targets/
# and put its name here.
JUDGE_TARGET = "gemini"

# --- Code tests -----------------------------------------------------------------

# Stop code written by a model if it's still running after this long (endless loops).
CODE_TIMEOUT_SECONDS = 10

# --- Retries and rate limits -------------------------------------------------

# How many times to retry a call that failed with a temporary error
# (rate limit or server error) before giving up on that test case.
MAX_RETRIES = 4

# Wait 2s before the first retry, then 4s, 8s, 16s (doubling each time).
# This is called "exponential backoff": it gives a busy server more and
# more room to recover instead of hammering it.
FIRST_RETRY_WAIT_SECONDS = 2

# Short pause after every real (non-cached) API call, to stay under rate
# limits. If you're on the free tier and see many "429" retries, raise it to 4.
SECONDS_BETWEEN_CALLS = 1

# --- Secrets -------------------------------------------------------------------

# Names of secret values in .env. Before saving results, we check that none of
# these values appear in the file, because the results file gets published.
SECRET_NAMES = ["GEMINI_API_KEY"]

# --- File locations ---------------------------------------------------------

# The folder this file is in. Building paths from it means the program works
# no matter which folder you run the command from.
PROJECT_DIR = Path(__file__).parent

TEST_CASES_DIR = PROJECT_DIR / "test_cases"
TARGETS_DIR = PROJECT_DIR / "targets"
CACHE_FILE = PROJECT_DIR / "cache" / "responses.json"
RESULTS_FILE = PROJECT_DIR / "docs" / "data" / "results.json"
