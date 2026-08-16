import os

from dotenv import load_dotenv

# Load .env FIRST, before importing any of our own modules below. Several of
# them (utils.py's DEV_USER_IDS, for one) read environment variables at
# import time rather than inside a function — if load_dotenv() ran after
# those imports, they'd see an empty environment and silently end up
# misconfigured.
load_dotenv()

import discord
from discord.ext import commands

import db
import slash_commands
from llm import check_api_online
from messaging import announce, send_ready_message
from utils import GUILD_JOIN_MESSAGE, TOKEN_THRESHOLD

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)
slash_commands.setup(bot)


@bot.event
async def on_ready() -> None:
    print(f"[m3mmo] Logged in as {bot.user} (id: {bot.user.id})")

    db.init_db()
    api_online = await check_api_online()
    print(f"[m3mmo] Anthropic API check: {'online' if api_online else 'UNREACHABLE'}")
    print(f"[m3mmo] Token usage: {db.get_total_tokens_used():,} / {TOKEN_THRESHOLD:,}")

    for guild in bot.guilds:
        await send_ready_message(guild)

        # Sync slash commands per-guild rather than globally: guild syncs
        # show up instantly, global syncs can take up to an hour to
        # propagate — instant is what you want while actively testing.
        try:
            bot.tree.copy_global_to(guild=guild)
            await bot.tree.sync(guild=guild)
        except discord.HTTPException as exc:
            print(f"[m3mmo] Failed to sync slash commands for {guild.name!r}: {exc}")


@bot.event
async def on_guild_join(guild: discord.Guild) -> None:
    print(f"[m3mmo] Joined new guild: {guild.name!r} (id: {guild.id})")
    await announce(guild, GUILD_JOIN_MESSAGE)


def main() -> None:
    if not TOKEN:
        raise RuntimeError(
            "DISCORD_TOKEN is not set. Add it to your .env file."
        )
    bot.run(TOKEN)


if __name__ == "__main__":
    main()
