import logging

from discord import Interaction
from models.ServerInfo import ServerInfo

import db

logger = logging.getLogger(__name__)


async def update_server_info(interaction: Interaction) -> None:
    try:
        info = ServerInfo.from_interaction(interaction)
        await db.update_server_info(info)
    except RuntimeError as e:
        logger.error(
            "Failed to update server info for %d", interaction.guild_id, exc_info=True
        )


def check_if_it_is_me(interaction: Interaction) -> bool:
    """
    Check if the person running the interaction is me
    """
    return interaction.user.id == 91724458082963456
