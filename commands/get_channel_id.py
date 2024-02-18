import logging

from discord import app_commands
import discord

from commands.utils import update_server_info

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

    channel_id = 0

    if channel:
        channel_id = channel.id
    elif interaction.channel:
        channel_id = interaction.channel.id
    else:
        await interaction.followup.send("No channel was specified")

    await interaction.followup.send(
        f"The channel id for <#{channel_id}> is `{channel_id}`"
    )
    await update_server_info(interaction)
