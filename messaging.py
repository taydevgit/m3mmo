"""
Helpers for actually delivering a message into a guild's channels.

Pulled out of bot.py on purpose: both bot.py's event handlers (on_ready,
on_guild_join) and slash_commands/dev_commands.py's /announce need this
logic, and having commands import straight from bot.py would create a
circular import (bot.py loads the command modules, which would then need to
import back from bot.py). This module has no dependency on bot.py at all,
so everything else can import from it freely.
"""

from typing import Optional

import discord

from utils import (
    GUILD_JOIN_CHANNEL_NAME,
    READY_CHANNEL_NAME,
    READY_MESSAGE,
)


def _postable_channel(guild: discord.Guild, channel_name: str) -> Optional[discord.TextChannel]:
    """Return the guild's channel named `channel_name` if it exists and the
    bot can post there, otherwise None."""
    channel = discord.utils.get(guild.text_channels, name=channel_name)
    if channel is not None and channel.permissions_for(guild.me).send_messages:
        return channel
    return None


async def announce(guild: discord.Guild, message: str) -> None:
    """Send `message` to GUILD_JOIN_CHANNEL_NAME in `guild`, falling back to
    the first text channel the bot can actually post in. Used for
    on_guild_join and the /announce dev command."""
    channel = _postable_channel(guild, GUILD_JOIN_CHANNEL_NAME)

    if channel is None:
        channel = next(
            (c for c in guild.text_channels if c.permissions_for(guild.me).send_messages),
            None,
        )

    if channel is None:
        print(f"[m3mmo] No postable channel found in guild: {guild.name!r}")
        return

    await channel.send(message)


async def send_ready_message(guild: discord.Guild) -> None:
    """Post READY_MESSAGE to the dedicated READY_CHANNEL_NAME channel only.
    No fallback: this is a personal bot with known servers/channels, so if
    that channel isn't there we just log it rather than posting status
    updates somewhere unexpected."""
    channel = _postable_channel(guild, READY_CHANNEL_NAME)

    if channel is None:
        print(
            f"[m3mmo] No #{READY_CHANNEL_NAME} channel found (or no permission) "
            f"in guild: {guild.name!r}"
        )
        return

    await channel.send(READY_MESSAGE)
