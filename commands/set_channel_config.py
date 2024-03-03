import logging

from discord import TextChannel, app_commands
import discord

import db

from commands.utils import update_server_info

logger = logging.getLogger(__name__)


usable_configs = ("use_webhook",)

boolean_options = ("true", "false", "yes", "no", "1", "0")


def str2bool(v: str) -> bool:
    return v.lower() in ("true", "1", "yes")


@app_commands.command(description="Set configuration for the channel")
@app_commands.describe(
    channel="The channel to configure",
    config="The specific configuration to change",
    value="The value of the configuration",
)
@app_commands.choices(
    config=[
        app_commands.Choice(name="use_webhook", value="use_webhook"),
    ]
)
async def set_channel_config(
    interaction: discord.Interaction, channel: TextChannel, config: str, value: str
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

    if config not in usable_configs:
        await interaction.response.send_message(
            f"config must be one of [{','.join(usable_configs)}]"
        )
        return

    if config == "use_webhook":
        value = value.lower()
        if value not in boolean_options:
            await interaction.response.send_message(
                f"config must be one of [{','.join(boolean_options)}]"
            )
            return

    await interaction.response.defer(ephemeral=True)

    token = await db.get_token_for_server(interaction.guild.id)
    if not token:
        await interaction.followup.send(
            "This discord server has not been set up yet. Run /setup first"
        )
        return

    if config == "use_webhook" and str2bool(value):
        # we need to check for permissions
        # check_perms

        # do we have the webhook?
        webhooks = []
        try:
            webhooks = await channel.webhooks()
        except discord.Forbidden:
            logger.exception(
                "Failed to look at webhooks for server [%d]", interaction.guild_id
            )
            await interaction.followup.send(
                "Failed to create the webhook, you need to give me `manage webhooks` permission"
            )
            return
        found = False
        for webhook in webhooks:
            if webhook.name == "TrogBotWebhook":
                found = True
                break

        if not found:
            # now create the webhook
            try:
                await channel.create_webhook(
                    name="TrogBotWebhook", reason="Created for TrogBot"
                )
            except discord.Forbidden:
                logger.exception(
                    "Failed to create webhooks for server [%d]", interaction.guild_id
                )
                await interaction.followup.send(
                    "Failed to create the webhook, you need to give me `manage webhooks` permission"
                )
                return
            except:
                logger.exception(
                    "Failed to create webhooks for server [%d]", interaction.guild_id
                )
                await interaction.followup.send(
                    "Failed to create webhook, ask nitrous why"
                )
                return

    await db.set_channel_config(interaction.guild.id, channel.id, config, value)

    # We overrided the bot class with MyClient, so we can use reload_server_config here
    # however, I have no clue how to fix pylint, so we have to ignore it
    await interaction.client.reload_server_config(interaction.guild.id)  # type: ignore
    await interaction.followup.send(f"[{config}] is now `{value}`")
    await update_server_info(interaction)
