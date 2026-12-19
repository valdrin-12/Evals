"""Target: Google Gemini, called directly through the official Google Gen AI SDK.

The prompt goes to the model exactly as written, with no system prompt or
app around it. That makes this the "baseline" to compare other targets against.
"""

import os

from dotenv import load_dotenv
from google import genai

import config

NAME = "Gemini"
DESCRIPTION = "Google's Gemini model, called directly with no extra instructions or app around it."
MODEL = config.GEMINI_MODEL

# Read GEMINI_API_KEY from the .env file. (Calling load_dotenv more than once is harmless.)
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("GEMINI_API_KEY is missing. Copy .env.example to .env and put your key in it.")

# One client for the whole run, so every call reuses the same connection.
client = genai.Client(api_key=api_key)

# Running totals, so run_evals.py can show what a run cost.
# "thinking" tokens are the model's hidden reasoning; they are billed like output tokens.
tokens_used = {"input": 0, "output": 0, "thinking": 0}


def ask(prompt):
    """Send one prompt to Gemini and return its text answer."""
    interaction = client.interactions.create(
        model=MODEL,
        input=prompt,
        # Don't keep a copy of this conversation on Google's servers.
        # We never continue a conversation, so we don't need it.
        store=False,
    )
    count_tokens(interaction.usage)

    # The model can return no text, e.g. when a safety filter blocks the answer.
    # We return a clear note instead of an empty string, so the website shows what happened.
    if not interaction.output_text:
        return f"[No text returned. Status: {interaction.status}]"
    return interaction.output_text


def count_tokens(usage):
    """Add this call's token counts to the running totals."""
    if usage is None:
        return
    tokens_used["input"] += usage.total_input_tokens or 0
    tokens_used["output"] += usage.total_output_tokens or 0
    tokens_used["thinking"] += usage.total_thought_tokens or 0
