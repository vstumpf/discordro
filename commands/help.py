import logging

from discord import app_commands
import discord

logger = logging.getLogger(__name__)


@app_commands.command(name="help", description="General help and info")
async def help_command(interaction: discord.Interaction):
    """
    Some basic info/help for the user
    """
    await interaction.response.defer(ephemeral=True)
    await interaction.followup.send(
        """\
Author: nitrous#toolowforzero

For more help, check out the discord here: https://discord.com/invite/qqC7qbr
Check out my other products here: https://www.troglodytes.net/

I will only contact you through the discord server."""
    )
