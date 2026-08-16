"""
General-use commands available to anyone m3mmo can see — not owner-gated.
Nothing lives here yet; this is the template for things like /clear.

When you're ready to add one, follow the same shape as dev_commands.py:
define the function inside setup(), decorate it with @bot.tree.command(...).
The only difference from a dev command is there's no _require_owner() call
at the top, unless a specific user command should still be restricted
somehow (e.g. to server admins via a permission check instead of the
owner-only one).
"""

from discord.ext import commands


def setup(bot: commands.Bot) -> None:
    # Example shape for a future command (uncomment `import discord` above
    # once you add one):
    #
    # @bot.tree.command(name="clear", description="Clear recent messages in this channel.")
    # async def clear_command(interaction: discord.Interaction, amount: int = 10) -> None:
    #     ...
    #
    pass
