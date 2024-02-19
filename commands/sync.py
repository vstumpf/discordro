import logging

from discord import app_commands
import discord

from config import admin_guild

from commands.utils import check_if_it_is_me

logger = logging.getLogger(__name__)


@app_commands.command(name="sync", description="Owner only")
async def sync(interaction: discord.Interaction):
    if not check_if_it_is_me(interaction):
        return await interaction.response.send_message("Wrong user")

    await interaction.response.defer(ephemeral=True)
    tree: discord.app_commands.tree.CommandTree = interaction.client.tree  # type: ignore
    count = await tree.sync()  # type: ignore
    count.extend(await tree.sync(guild=discord.Object(id=admin_guild)))  # type: ignore
    logger.info("Command tree synced.")
    await interaction.followup.send(f"Synced {len(count)} commands globally")
