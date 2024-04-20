import logging

from discord import app_commands
import discord

import db

from models.Features import FeatureEnum, get_features_from_db
from commands.utils import check_if_it_is_me

logger = logging.getLogger(__name__)

usable_features = [app_commands.Choice(name=f.name, value=f.value) for f in FeatureEnum]


@app_commands.command(description="Disable a feature for a given server_id")
@app_commands.choices(
    feature=usable_features
)
async def disable_feature(
    interaction: discord.Interaction, server_id_str: str, feature: FeatureEnum
):
    """
    Command for disabling a feature
    """

    if not check_if_it_is_me(interaction):
        return await interaction.response.send_message("Wrong user")

    server_id = int(server_id_str)
    await db.unset_server_feature(server_id, feature.value)
    features = await get_features_from_db(server_id)
    msg = f"The server [{server_id}] has features {[f.name for f in features]}"
    await interaction.response.send_message(msg)
