from dataclasses import dataclass
from discord import Guild, Interaction


@dataclass
class ServerInfo:
    """Class for a discord server's information"""

    server_id: str
    server_name: str
    owner_id: str
    owner_name: str | None = None

    @staticmethod
    def from_guild(guild: Guild) -> "ServerInfo":
        info = ServerInfo(str(guild.id), guild.name, str(guild.owner_id))
        if guild.owner:
            info.owner_name = str(guild.owner.name)
        return info

    @staticmethod
    def from_interaction(interaction: Interaction) -> "ServerInfo":
        if interaction.guild is None:
            raise RuntimeError("Creating ServerInfo from a non-guild interaction!")
        info = ServerInfo(
            str(interaction.guild.id),
            interaction.guild.name,
            str(interaction.guild.owner_id),
        )

        if interaction.user.id != interaction.guild.owner_id:
            raise RuntimeError("Creating ServerInfo from non-owner interaction!")

        info.owner_name = interaction.user.name
        return info
