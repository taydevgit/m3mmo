"""
Central place for bot copy/config you (the architect) can tweak without
digging through bot.py's event logic.
"""

# Sent to a channel every time the bot successfully connects/starts up
# (fires on every restart, not just the first run).
READY_MESSAGE = "m3mmo is online. [placeholder - edit READY_MESSAGE in utils.py]"

# Sent to a new server the moment the bot is added to it.
GUILD_JOIN_MESSAGE = (
    "Thanks for adding m3mmo! [placeholder - edit GUILD_JOIN_MESSAGE in utils.py]"
)

# Preferred channel name bot.py looks for first when announcing either
# message above. If a guild has no channel with this name (or the bot can't
# post there), bot.py falls back to the first text channel it has
# permission to send messages in.
ANNOUNCE_CHANNEL_NAME = "general"
