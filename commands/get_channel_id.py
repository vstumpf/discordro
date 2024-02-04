import logging

from discord import app_commands
import discord

import db

logger = logging.getLogger(__name__)


@app_commands.command(description="Get the channel id")
async def get_channel_id(
    interaction: discord.Interaction, channel: discord.TextChannel | None
):
    """
    Set the itemlink url for a discord server.
    """

    if interaction.guild is None:
        await interaction.response.send_message(
            "Somehow guild is None, report this", ephemeral=True
        )
        return

    if interaction.user.id != interaction.guild.owner_id:
        await interaction.response.send_message(
            "You're not the owner of this discord!", ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)

    if not channel:
        channel = interaction.channel

    await interaction.followup.send(
        f"The channel id for <#{channel.id}> is `{channel.id}`"
    )
