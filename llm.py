"""
Anthropic API connectivity check + token-budget guardrail for m3mmo.

TOKEN_THRESHOLD (defined in utils.py) is an all-time cumulative hard cap
tracked in d3v.db. Once total usage crosses it, check_token_limits() starts
returning False, and send_message() below refuses to make the API call at
all rather than making it anyway. There's deliberately no auto-reset here —
clearing it is a manual action (db.reset_token_usage), reserved for a
future owner-only dev command, specifically so nobody can accidentally, or
maliciously, blow past the budget and have it quietly reset itself.
"""

import os
from typing import Optional

import anthropic

import db
from utils import TOKEN_THRESHOLD

# Cheap/fast default for early testing. Double-check this alias is still
# current in Anthropic's docs before relying on it long-term — swap it out
# per call via send_message(..., model=...) as needed.
DEFAULT_MODEL = "claude-3-5-haiku-latest"

_client: Optional[anthropic.AsyncAnthropic] = None


class TokenLimitExceededError(RuntimeError):
    """Raised when an LLM call is refused because TOKEN_THRESHOLD has
    already been reached or exceeded."""


def get_client() -> anthropic.AsyncAnthropic:
    """Lazily create a single shared async Anthropic client.

    Using AsyncAnthropic (not the sync anthropic.Anthropic client) is
    deliberate: bot.py runs entirely on discord.py's asyncio event loop, and
    a blocking synchronous HTTP call here would stall that loop — and the
    whole bot, including its Discord heartbeat — for the duration of every
    request.
    """
    global _client
    if _client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is not set. Add it to your .env file.")
        _client = anthropic.AsyncAnthropic(api_key=api_key)
    return _client


async def check_api_online() -> bool:
    """Confirm the Anthropic API is reachable and the API key is valid.

    Deliberately calls the models-list endpoint rather than sending an
    actual message: listing models doesn't consume any token quota, so this
    check is free to run as often as needed (e.g. every bot startup, or an
    on-demand Discord command) without eating into TOKEN_THRESHOLD.
    """
    try:
        await get_client().models.list(limit=1)
        return True
    except anthropic.APIError as exc:
        print(f"[m3mmo] Anthropic API check failed: {exc}")
        return False


def check_token_limits() -> bool:
    """True if we're still under TOKEN_THRESHOLD, False if API calls should
    be refused. This is the guardrail — call it BEFORE making any LLM
    request that would spend tokens."""
    return db.get_total_tokens_used() < TOKEN_THRESHOLD


async def send_message(prompt: str, *, model: str = DEFAULT_MODEL, max_tokens: int = 1024) -> str:
    """Send a single-turn message to the model, enforcing the token-budget
    guardrail first.

    Raises TokenLimitExceededError — and makes no API call at all — if
    TOKEN_THRESHOLD has already been reached. On success, logs the usage
    from this call to d3v.db before returning the reply text.
    """
    if not check_token_limits():
        raise TokenLimitExceededError(
            f"m3mmo has used {db.get_total_tokens_used():,} tokens, at or over "
            f"the {TOKEN_THRESHOLD:,} token cap. API call refused."
        )

    response = await get_client().messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )

    db.record_token_usage(
        model=model,
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
    )

    return "".join(block.text for block in response.content if block.type == "text")
