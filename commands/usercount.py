import logging

from discord import app_commands
import discord

from commands.utils import update_server_info

logger = logging.getLogger(__name__)


@app_commands.command(description="Test number of users")
async def usercount(interaction: discord.Interaction):
    """
    Print the user_count that we use
    """

    await interaction.response.defer(ephemeral=True)

    if not interaction.guild:
        await interaction.followup.send("We can't find your guild, is there a problem?")
        return

    if interaction.user.id != interaction.guild.owner_id:
        await interaction.followup.send("You're not the owner of this discord!")
        return

    await interaction.followup.send(
        "We are currently reporting about "
        f"{interaction.guild.member_count}"
        " members in your guild."
    )

    await update_server_info(interaction)
