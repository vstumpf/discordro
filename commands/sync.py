import logging

from discord import app_commands
import discord

logger = logging.getLogger(__name__)


def check_if_it_is_me(interaction: discord.Interaction) -> bool:
    """
    Check if the person running the interaction is me
    """
    return interaction.user.id == 91724458082963456


@app_commands.command(name="sync", description="Owner only")
async def sync(interaction: discord.Interaction):
    if not check_if_it_is_me(interaction):
        return await interaction.response.send_message("Wrong user")

    await interaction.response.defer(ephemeral=True)
    count = await interaction.client.tree.sync()  # type: ignore
    logger.info("Command tree synced.")
    await interaction.followup.send(f"Synced {len(count)} commands globally")
