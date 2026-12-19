"""Asks a target a question, using the cache and retrying temporary errors.

Every model call in the project goes through ask_target(), including the
LLM judge, so caching and retries work the same way everywhere.
"""

import importlib
import time

import config
from evals import cache

# Targets we've already loaded, by name. run_evals.py reads this at the end
# to print how many tokens each one used.
loaded_targets = {}


def load_target(name):
    """Load targets/<name>.py and return it as a module.

    importlib.import_module loads a Python file from its name given as a
    string. That's what lets `--target gemini` find targets/gemini.py
    without a hard-coded list: adding a new target is just adding a file.
    """
    if name not in loaded_targets:
        if not (config.TARGETS_DIR / f"{name}.py").exists():
            raise SystemExit(f"Unknown target '{name}'. Available: {', '.join(list_targets())}")
        loaded_targets[name] = importlib.import_module(f"targets.{name}")
    return loaded_targets[name]


def list_targets():
    """Return the names of all target files, e.g. ['gemini', 'mathhelper']."""
    names = [file.stem for file in config.TARGETS_DIR.glob("*.py")]
    return sorted(name for name in names if name != "__init__")


def ask_target(target_name, prompt, use_cache=True):
    """Ask a target one question. Returns (answer, came_from_cache)."""
    target = load_target(target_name)
    key = cache.make_key(target_name, target.MODEL, prompt)

    if use_cache:
        saved = cache.get(key)
        if saved is not None:
            return saved["output"], True

    output = call_with_retries(target.ask, prompt)
    cache.put(key, {"target": target_name, "model": target.MODEL, "prompt": prompt, "output": output})

    # A short pause after each real call helps us stay under rate limits.
    time.sleep(config.SECONDS_BETWEEN_CALLS)
    return output, False


def call_with_retries(ask, prompt):
    """Call ask(prompt), waiting and retrying if the error is temporary."""
    wait_seconds = config.FIRST_RETRY_WAIT_SECONDS
    for attempt in range(1, config.MAX_RETRIES + 1):
        try:
            return ask(prompt)
        except Exception as error:
            if not is_temporary(error):
                raise  # retrying won't help, so pass the error up right away
            print(f"      {describe_error(error)}. Retry {attempt}/{config.MAX_RETRIES} in {wait_seconds}s...")
            time.sleep(wait_seconds)
            wait_seconds = wait_seconds * 2

    # Last try. If this fails too, the error goes up to the caller,
    # which records it for this test case and moves on to the next one.
    return ask(prompt)


def is_temporary(error):
    """Decide whether an error is worth retrying.

    HTTP status codes tell us what went wrong:
      429 = "too many requests" (rate limit): waiting fixes it.
      5xx = the server had a problem: often gone a few seconds later.
      other 4xx (400 bad request, 401 wrong key, ...) = our fault: retrying gives the same error.
    Different libraries store the code under different names, so we check both.
    """
    status = getattr(error, "status_code", None) or getattr(error, "code", None)
    if not isinstance(status, int):
        # No status code usually means a network problem or timeout, which is worth retrying.
        return True
    return status == 429 or status >= 500


def describe_error(error):
    """A short, readable description of an error for the progress output."""
    status = getattr(error, "status_code", None) or getattr(error, "code", None)
    if isinstance(status, int):
        return f"HTTP {status} ({type(error).__name__})"
    return type(error).__name__
