import logging

from discord import app_commands
import discord

import db

from commands.utils import update_server_info

logger = logging.getLogger(__name__)


@app_commands.command(description="Set the channel for logs")
async def set_log_channel(interaction: discord.Interaction):
    """
    Set the channel for logs.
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

    if (not interaction.channel) or (
        not isinstance(interaction.channel, discord.TextChannel)
    ):
        await interaction.response.send_message(
            "You need to run this in a text channel"
        )
        return

    await interaction.response.defer(ephemeral=True)

    token = await db.get_token_for_server(interaction.guild.id)
    if not token:
        await interaction.followup.send(
            "This discord server has not been set up yet. Run /setup first"
        )
        return

    await db.set_server_config(
        interaction.guild.id, "log_channel", str(interaction.channel.id)
    )

    await interaction.client.reload_server_config(interaction.guild.id)  # type: ignore
    await interaction.followup.send(
        f"The log_channel has been set to {interaction.channel.name}."
    )
    await update_server_info(interaction)
