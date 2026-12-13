"""Groq LLM provider.

All language-model calls in the system go through this file.
The API key is read from the GROQ_API_KEY environment variable.
It is never written in code and never shared in chat.
"""

import os

from openai import OpenAI

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_MODEL = "openai/gpt-oss-120b"


def get_client() -> OpenAI:
    """Create the Groq client from the environment variable."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not set in this terminal session"
        )
    return OpenAI(base_url=GROQ_BASE_URL, api_key=api_key)


def ask_groq(system_prompt: str, user_prompt: str) -> str:
    """Send one prompt to Groq and return the reply text."""
    client = get_client()
    model = os.getenv("LLM_MODEL", DEFAULT_MODEL)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        reasoning_effort="low",
        max_completion_tokens=1024,
    )

    content = response.choices[0].message.content
    if not content or not content.strip():
        raise RuntimeError("Groq returned an empty response")
    return content.strip()