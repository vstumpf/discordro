import logging

from discord import app_commands
import discord

import db

from commands.utils import update_server_info

logger = logging.getLogger(__name__)


usable_configs = ("avatar_url", "text_encoding", "use_nickname", "itemlink_base64")

boolean_options = ("true", "false", "yes", "no", "1", "0")

codec_options = ("ascii", "cp1251", "cp1256", "cp950", "latin-1", )


def str2bool(v: str) -> bool:
    return v.lower() in ("true", "1", "yes")


@app_commands.command(description="Set configuration for the server")
@app_commands.describe(
    config="The specific configuration to change",
    value="The value of the configuration. Leave blank to unset",
)
@app_commands.choices(
    config=[
        app_commands.Choice(name="avatar_url", value="avatar_url"),
        app_commands.Choice(name="text_encoding", value="text_encoding"),
        app_commands.Choice(name="use_nickname", value="use_nickname"),
        app_commands.Choice(name="itemlink_base64", value="itemlink_base64")
    ]
)
async def set_server_config(
    interaction: discord.Interaction, config: str, value: str | None
):
    """
    Set the server config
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

    if config not in usable_configs:
        await interaction.response.send_message(
            f"config must be one of [{','.join(usable_configs)}]"
        )
        return

    await interaction.response.defer(ephemeral=True)

    token = await db.get_token_for_server(interaction.guild.id)
    if not token:
        await interaction.followup.send(
            "This discord server has not been set up yet. Run /setup first"
        )
        return

    if config == "avatar_url":
        if value and not value.startswith("http"):
            await interaction.followup.send(
                "The link must start with `http://` or `https://`"
            )
            return
    elif config == "text_encoding":
        if value not in codec_options:
            await interaction.followup.send(
                f"The value must be one of [{','.join(codec_options)}]"
            )
            return
    elif config in ("use_nickname", "itemlink_base64") and value:
        value = value.lower()
        if value not in boolean_options:
            await interaction.response.send_message(
                f"value must be one of [{','.join(boolean_options)}]"
            )
            return

    if value:
        await db.set_server_config(interaction.guild.id, config, value)
        await interaction.followup.send(f"[{config}] is now `{value}`")
    else:
        configs = await db.get_server_config(interaction.guild.id)
        if config in configs:
            old_value = configs[config]
            await interaction.followup.send(
                f"[{config}] is unset, old value is [{old_value}]"
            )
        else:
            await interaction.followup.send(f"[{config}] is now `{value}`")
        await db.unset_server_config(interaction.guild.id, config)

    # We overrided the bot class with MyClient, so we can use reload_server_config here
    # however, I have no clue how to fix pylint, so we have to ignore it
    await interaction.client.reload_server_config(interaction.guild.id)  # type: ignore
    await update_server_info(interaction)
