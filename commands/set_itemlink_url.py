import logging

from discord import app_commands
import discord

import db

from commands.utils import update_server_info

logger = logging.getLogger(__name__)


testurl = "000021jn%252505%2600)135)12Z)00)00"


@app_commands.command(description="Set the itemlink url")
@app_commands.describe(
    url="The base link to the item link module. Leave blank to unset"
)
async def set_itemlink_url(interaction: discord.Interaction, url: str | None):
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

    if not url is None and not url.startswith("http"):
        await interaction.response.send_message(
            "The url must start with `http` or `https`", ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)

    token = await db.get_token_for_server(interaction.guild.id)
    if not token:
        await interaction.followup.send(
            "This discord server has not been set up yet. Run /setup first"
        )
        return

    await db.set_server_config(interaction.guild.id, "itemlink_url", url or "")

    if url:
        # We overrided the bot class with MyClient, so we can use reload_server_config here
        # however, I have no clue how to fix pylint, so we have to ignore it
        await interaction.client.reload_server_config(interaction.guild.id)  # type: ignore
        await interaction.followup.send(
            f"The base url has been set. The test url is: {url}{testurl}"
        )
    else:
        await interaction.followup.send(
            "The itemlink_url has been unset. Falling back to normal item linking"
        )
    await update_server_info(interaction)
