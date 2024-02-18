import logging
from typing import Union
from textwrap import dedent

from discord import app_commands
import discord

import db

from commands.utils import update_server_info

from config import log_channel

logger = logging.getLogger(__name__)


@app_commands.command(description="Set up the bot")
@app_commands.describe(ro_channel0="The channel that you want to link, without the #")
async def setup(
    interaction: discord.Interaction,
    ro_channel0: str,
    discord_channel0: discord.TextChannel,
    ro_channel1: Union[str, None],
    discord_channel1: Union[discord.TextChannel, None],
):
    """
    Create a base template with a token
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

    if ro_channel0.startswith("#") or ro_channel0.startswith("<"):
        await interaction.response.send_message(
            "Do not add the # before, just use something like `main`", ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)

    token = await db.get_token_for_server(interaction.guild.id)
    if not token:
        token = await db.generate_token(interaction.guild.id, 100)
        logchn = interaction.client.get_channel(log_channel)
        log = (
            f"Created a token for [{interaction.guild.name}] by "
            f"{interaction.user.name}#{interaction.user.discriminator}"
        )
        if logchn and isinstance(logchn, discord.TextChannel):
            await logchn.send(log)
        logger.info(log)

    conf = dedent(
        f"""\
    discord_ip: www.troglodytes.net
    discord_port: 7851
    server_id: {interaction.guild_id}
    token: {token}

    discord_channel0: {discord_channel0.id}
    ro_channel0: #{ro_channel0}"""
    )

    if ro_channel1 and discord_channel1:
        conf += dedent(
            f"""

        discord_channel1: {discord_channel1.id}
        ro_channel1: #{ro_channel1}"""
        )

    msg = dedent(
        f"""\
I've generated a config for you to use!
Create `conf/import/discord_conf.txt` and add the following:
```
{conf}
```
If you need to add any more channels, use the same format. Limit of 5 channels.
The token is only valid for discord servers of less than 100 users.
If you need more, you will have to enroll in a subscription."""
    )

    await interaction.followup.send(msg)
    await update_server_info(interaction)
