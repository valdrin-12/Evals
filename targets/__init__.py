"""Targets: the AI systems we evaluate. One file per target.

Every target file defines four things:
    NAME         - the name shown on the website, e.g. "Gemini"
    DESCRIPTION  - one sentence shown on the website
    MODEL        - which model/version answers (part of the cache key)
    ask(prompt)  - takes a question as a string, returns the answer as a string
"""
