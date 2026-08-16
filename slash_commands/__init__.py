"""
Single entry point for registering every slash command onto the bot's
command tree.

bot.py only needs `import slash_commands` and `slash_commands.setup(bot)`
— it doesn't need to know dev_commands.py and user_commands.py exist as
separate files. To add a new command file later (e.g. a third category),
create the module, give it its own setup(bot) function following the same
pattern as the two below, then add one line here.

Named "slash_commands" rather than "commands" on purpose, so it can't be
confused with (or accidentally shadow) discord.ext.commands, which bot.py
also imports as `commands`.
"""

from discord.ext import commands

from . import dev_commands, user_commands


def setup(bot: commands.Bot) -> None:
    dev_commands.setup(bot)
    user_commands.setup(bot)
