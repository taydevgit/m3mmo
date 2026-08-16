"""
Central place for bot copy/config you (the architect) can tweak without
digging through bot.py's event logic. Holds both hardcoded constants and
config read from .env — bot.py loads .env (via load_dotenv()) before
importing anything else specifically so values read here at import time,
like DEV_USER_IDS below, are already populated.

Personality: m3mmo is themed as a German Shepherd companion — loyal, eager,
and helpful, with small dog-reference flavor text (e.g. "Fetching that for
you!", "Sniffing this out..."). This voice should carry into the LLM system
prompt once the Anthropic integration is built, not just these static
messages.
"""

import os

# --- on_ready ---------------------------------------------------------
# Sent every time the bot successfully connects/starts up (fires on every
# restart, not just the first run) to the dedicated status channel below.
# This is a personal bot with known servers/channels, so there's no
# fallback here on purpose: if the channel isn't there, bot.py just logs
# it to the console instead of guessing somewhere else to post.
READY_MESSAGE = "Ears up, tail wagging — m3mmo is online and ready to help."
READY_CHANNEL_NAME = "m3mmo"

# --- on_guild_join ------------------------------------------------------
# Sent to a new server the moment the bot is added to it. Unlike the ready
# message, this DOES fall back to any postable channel if
# GUILD_JOIN_CHANNEL_NAME doesn't exist yet, since a brand-new guild won't
# have your usual channel layout set up.
GUILD_JOIN_MESSAGE = (
    "Woof! Thanks for bringing m3mmo into the pack — loyal, eager, "
    "and ready to fetch whatever you need."
)
GUILD_JOIN_CHANNEL_NAME = "general"

# --- LLM guardrails -------------------------------------------------------
# All-time cumulative token cap tracked in d3v.db (see db.py). Once total
# usage across every Anthropic API call ever made reaches this number,
# llm.check_token_limits() starts returning False and every LLM-calling
# code path must refuse to make further calls. This is a hard cap with no
# auto-reset on purpose — see llm.py for why. Raising/resetting it is a
# deliberate manual action, reserved for an owner-only dev command later.
TOKEN_THRESHOLD = 1_000_000

# --- Dev command access ---------------------------------------------------
# Discord user IDs allowed to run anything in slash_commands/dev_commands.py
# — deliberately NOT the same thing as bot.is_owner() (that checks the
# Discord Developer Portal application owner, a much heavier permission:
# regenerating the token, deleting the app, etc.). This is just "who can run
# /announce, /llm_status, and future dev commands," kept as one explicit,
# readable list rather than a Discord role, so it works identically in
# every guild and in DMs, with no per-server setup to maintain.
#
# Set in .env as a comma-separated list of numeric Discord user IDs, e.g.:
#   DEV_USER_IDS=111111111111111111,222222222222222222
# Get an ID by enabling Developer Mode in Discord (User Settings -> Advanced),
# then right-click the account -> Copy User ID.
def _parse_dev_user_ids() -> frozenset:
    ids = set()
    for raw in os.getenv("DEV_USER_IDS", "").split(","):
        raw = raw.strip()
        if not raw:
            continue
        try:
            ids.add(int(raw))
        except ValueError:
            print(f"[m3mmo] Ignoring invalid DEV_USER_IDS entry: {raw!r}")
    return frozenset(ids)


DEV_USER_IDS = _parse_dev_user_ids()
