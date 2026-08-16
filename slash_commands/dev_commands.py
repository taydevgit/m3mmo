"""
Dev commands: introspection and controls over m3mmo's internals (API
status, token usage, database access, etc.) restricted to a fixed, explicit
list of trusted people — currently just the two of you — never regular
server members.

Every command in here starts with the same gate, _require_dev(), which
checks the caller's Discord user ID against DEV_USER_IDS (utils.py, set via
.env). When you add a new dev command (e.g. one that reads/writes the
databases), copy the shape of llm_status_command below: call _require_dev()
first and return immediately if it's False.
"""

import discord
from discord import app_commands
from discord.ext import commands

import db
from llm import check_api_online
from messaging import announce
from utils import DEV_USER_IDS, TOKEN_THRESHOLD


async def _require_dev(interaction: discord.Interaction) -> bool:
    """Shared gate for every dev command. Returns True if the caller's
    Discord user ID is in DEV_USER_IDS; otherwise replies with a rejection
    (visible only to them) and returns False."""
    if interaction.user.id in DEV_USER_IDS:
        return True
    await interaction.response.send_message(
        "This command is limited to m3mmo's dev users.", ephemeral=True
    )
    return False


def setup(bot: commands.Bot) -> None:
    """Register every dev command onto bot.tree. Called once from
    slash_commands/__init__.py, which bot.py calls once at startup."""

    @bot.tree.command(
        name="announce", description="Broadcast a message to every server m3mmo is in."
    )
    @app_commands.describe(message="The announcement text to broadcast.")
    async def announce_command(interaction: discord.Interaction, message: str) -> None:
        if not await _require_dev(interaction):
            return

        await interaction.response.defer(ephemeral=True)
        for guild in bot.guilds:
            await announce(guild, message)
        await interaction.followup.send(
            f"Announcement sent to {len(bot.guilds)} server(s).", ephemeral=True
        )

    @bot.tree.command(
        name="llm_status",
        description="Check whether the Anthropic API is reachable and report token usage.",
    )
    async def llm_status_command(interaction: discord.Interaction) -> None:
        if not await _require_dev(interaction):
            return

        await interaction.response.defer(ephemeral=True)
        online = await check_api_online()
        used = db.get_total_tokens_used()
        status = "reachable" if online else "NOT reachable"
        await interaction.followup.send(
            f"Anthropic API: {status}. Token usage: {used:,} / {TOKEN_THRESHOLD:,}.",
            ephemeral=True,
        )

    # Next dev commands to add here as they're designed: things like a
    # /reset-usage wrapping db.reset_token_usage(), or commands that query
    # m3mmory.db directly. Same pattern each time: define the function,
    # decorate with @bot.tree.command(...), call _require_dev() first.
