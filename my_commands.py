import logging
from typing import Union
from textwrap import dedent

from discord import app_commands
import discord

import db

from config import log_channel

logger = logging.getLogger(__name__)

def check_if_it_is_me(interaction: discord.Interaction) -> bool:
    """
    Check if the person running the interaction is me
    """
    return interaction.user.id == 91724458082963456

@app_commands.command(description="Generate a token for a given server_id")
async def generate_token(interaction: discord.Interaction,
                                  guild_id_str: str,
                                  max_members: int):
    """
    Command for generating a token
    """

    if not check_if_it_is_me(interaction):
        return await interaction.response.send_message('Wrong user')

    guild_id = int(guild_id_str)
    token = await db.generate_token(guild_id, max_members)
    await interaction.response.send_message(f'Token for {guild_id}, {max_members} is `{token}`!')


@app_commands.command(name="help", description="General help and info")
async def help_command(interaction: discord.Interaction):
    """
    Some basic info/help for the user
    """
    await interaction.response.defer(ephemeral=True)
    await interaction.followup.send("""\
Author: nitrous#0001

For more help, check out the discord here: https://discord.com/invite/qqC7qbr
Check out my other products here: https://www.troglodytes.net/

I will only contact you through the discord server.""")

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

    await interaction.followup.send("We are currently reporting about "
                                    f"{interaction.guild.member_count}"
                                    " members in your guild.")


@app_commands.command(description="Set up the bot")
@app_commands.describe(ro_channel0="The channel that you want to link, without the #")
async def setup(interaction: discord.Interaction,
                ro_channel0: str, discord_channel0: discord.TextChannel,
                ro_channel1: Union[str, None], discord_channel1: Union[discord.TextChannel, None],
                ):
    """
    Create a base template with a token
    """

    if interaction.guild is None:
        await interaction.response.send_message(
            'Somehow guild is None, report this',
            ephemeral=True)
        return

    if interaction.user.id != interaction.guild.owner_id:
        await interaction.response.send_message(
            "You're not the owner of this discord!",
            ephemeral=True)
        return

    if ro_channel0.startswith('#') or ro_channel0.startswith('<'):
        await interaction.response.send_message(
            'Do not add the # before, just use something like `main`',
            ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)

    token = await db.get_token_for_server(interaction.guild.id)
    if not token:
        token = await db.generate_token(interaction.guild.id, 100)
        logchn = interaction.client.get_channel(log_channel)
        log = (f"Created a token for [{interaction.guild.name}] by "
            f"{interaction.user.name}#{interaction.user.discriminator}")
        if logchn and isinstance(logchn, discord.TextChannel):
            await logchn.send(log)
        logger.info(log)


    conf = dedent(f"""\
    discord_ip: www.troglodytes.net
    discord_port: 7851
    server_id: {interaction.guild_id}
    token: {token}

    discord_channel0: {discord_channel0.id}
    ro_channel0: #{ro_channel0}""")

    if ro_channel1 and discord_channel1:
        conf += dedent(f"""

        discord_channel1: {discord_channel1.id}
        ro_channel1: #{ro_channel1}""")

    msg = dedent(f"""\
I've generated a config for you to use!
Create `db/import/discord_conf.txt` and add the following:
```
{conf}
```
If you need to add any more channels, use the same format. Limit of 5 channels.
The token is only valid for discord servers of less than 100 users.
If you need more, you will have to enroll in a subscription.""")

    await interaction.followup.send(msg)
