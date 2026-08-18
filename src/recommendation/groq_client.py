"""Groq API client wrapper."""

import logging
import os

from groq import Groq
from groq.types.chat import ChatCompletion

logger = logging.getLogger(__name__)


class GroqError(Exception):
    """Groq API error."""


def get_groq_client() -> Groq:
    """Get Groq client with API key from environment."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise GroqError("GROQ_API_KEY not set in environment")
    return Groq(api_key=api_key)


DEFAULT_MODEL = "openai/gpt-oss-120b"


def call_groq(
    messages: list[dict],
    model: str | None = None,
    temperature: float = 0.3,
    max_tokens: int = 2000,
) -> str:
    """
    Call Groq chat completions API.

    Args:
        messages: List of message dicts with 'role' and 'content'
        model: Model name (defaults to GROQ_MODEL env var or openai/gpt-oss-120b)
        temperature: Sampling temperature
        max_tokens: Maximum tokens in response

    Returns:
        Response content as string

    Raises:
        GroqError: On API error
    """
    model = model or os.getenv("GROQ_MODEL", DEFAULT_MODEL)
    client = get_groq_client()

    try:
        logger.debug(f"Calling Groq with model={model}, messages={len(messages)}")
        response: ChatCompletion = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        logger.debug(f"Groq response: {content[:200]}...")
        return content
    except Exception as e:
        logger.error(f"Groq API error: {e}")
        raise GroqError(f"Groq API call failed: {e}") from e
