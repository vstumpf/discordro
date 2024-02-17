import logging

from discord import app_commands
import discord

import db

logger = logging.getLogger(__name__)


def check_if_it_is_me(interaction: discord.Interaction) -> bool:
    """
    Check if the person running the interaction is me
    """
    return interaction.user.id == 91724458082963456


@app_commands.command(description="Generate a token for a given server_id")
async def generate_token(
    interaction: discord.Interaction, guild_id_str: str, max_members: int
):
    """
    Command for generating a token
    """

    if not check_if_it_is_me(interaction):
        return await interaction.response.send_message("Wrong user")

    guild_id = int(guild_id_str)
    token = await db.generate_token(guild_id, max_members)
    await interaction.response.send_message(
        f"Token for {guild_id}, {max_members} is `{token}`!"
    )
