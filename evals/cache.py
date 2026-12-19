"""Saves every model answer to cache/responses.json, so re-running doesn't pay for the same answer twice.

Each answer is stored under a key made by hashing (target, model, prompt).
A hash turns any text into a short, fixed-length fingerprint: the same text
always gives the same hash, and different text gives a different one.
So asking the same question to the same model finds the saved answer, and
changing the model in config.py automatically creates new keys (a cache miss).
"""

import hashlib
import json

import config


def make_key(target_name, model, prompt):
    """Return the cache key for one question to one model."""
    text = f"{target_name}|{model}|{prompt}"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_all():
    """Read the whole cache file, or start with an empty cache if it doesn't exist yet."""
    if not config.CACHE_FILE.exists():
        return {}
    with open(config.CACHE_FILE, encoding="utf-8") as file:
        return json.load(file)


# Read the file once when the program starts, then keep it in memory.
saved_answers = load_all()


def get(key):
    """Return the saved entry for this key, or None if we've never asked this question."""
    return saved_answers.get(key)


def put(key, entry):
    """Remember a new answer and write the file right away.

    Writing immediately (instead of once at the end) means answers we already
    paid for are kept even if the run crashes halfway.
    """
    saved_answers[key] = entry
    config.CACHE_FILE.parent.mkdir(exist_ok=True)
    with open(config.CACHE_FILE, "w", encoding="utf-8") as file:
        json.dump(saved_answers, file, indent=2, ensure_ascii=False)
