import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

from utils import ANNOUNCE_CHANNEL_NAME, GUILD_JOIN_MESSAGE, READY_MESSAGE

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)


async def announce(guild: discord.Guild, message: str) -> None:
    """Send `message` to ANNOUNCE_CHANNEL_NAME in `guild`, falling back to
    the first text channel the bot can actually post in."""
    channel = discord.utils.get(guild.text_channels, name=ANNOUNCE_CHANNEL_NAME)

    if channel is None or not channel.permissions_for(guild.me).send_messages:
        channel = next(
            (c for c in guild.text_channels if c.permissions_for(guild.me).send_messages),
            None,
        )

    if channel is None:
        print(f"[m3mmo] No postable channel found in guild: {guild.name!r}")
        return

    await channel.send(message)


@bot.event
async def on_ready() -> None:
    print(f"[m3mmo] Logged in as {bot.user} (id: {bot.user.id})")
    for guild in bot.guilds:
        await announce(guild, READY_MESSAGE)


@bot.event
async def on_guild_join(guild: discord.Guild) -> None:
    print(f"[m3mmo] Joined new guild: {guild.name!r} (id: {guild.id})")
    await announce(guild, GUILD_JOIN_MESSAGE)


def main() -> None:
    if not TOKEN:
        raise RuntimeError(
            "DISCORD_TOKEN is not set. Copy .env.example to .env and add your bot token."
        )
    bot.run(TOKEN)


if __name__ == "__main__":
    main()
