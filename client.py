import asyncio
import logging

from typing import TYPE_CHECKING

import discord
import discord.ext.commands

import db

from models.SocketDataHandler import SocketDataHandler
from models.ServerInfo import ServerInfo

from config import admin_guild

from metrics import Metrics

from commands.set_itemlink_url import set_itemlink_url
from commands.set_log_channel import set_log_channel
from commands.set_channel_config import set_channel_config
from commands.get_channel_id import get_channel_id
from commands.set_server_config import set_server_config
from commands.setup import setup
from commands.generate_token import generate_token
from commands.help import help_command
from commands.usercount import usercount
from commands.sync import sync
from commands.enable_feature import enable_feature
from commands.disable_feature import disable_feature

if TYPE_CHECKING:
    from models.ROServer import ROServer


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class MyClient(discord.ext.commands.Bot):
    """
    Our bot subclass
    """

    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!?!", intents=intents)

        self.tree.add_command(generate_token, guild=discord.Object(id=admin_guild))
        self.tree.add_command(sync, guild=discord.Object(id=admin_guild))
        self.tree.add_command(enable_feature, guild=discord.Object(id=admin_guild))
        self.tree.add_command(disable_feature, guild=discord.Object(id=admin_guild))
        self.tree.add_command(setup)
        self.tree.add_command(help_command)
        self.tree.add_command(usercount)
        self.tree.add_command(set_itemlink_url)
        self.tree.add_command(set_log_channel)
        self.tree.add_command(get_channel_id)
        self.tree.add_command(set_channel_config)
        self.tree.add_command(set_server_config)
        # add command to delete a request channel in the request category

        self.metrics = Metrics()

        self.disserver2ROserver: dict[int, ROServer] = {}

    async def on_ready(self):
        """
        Callback on ready
        """
        logger.info("We have logged into discord as %s", self.user)

        await db.create_tables()

        SocketDataHandler.client = self
        server = await self.start_server("0.0.0.0", 7851)
        addrs = ", ".join(str(sock.getsockname()) for sock in server.sockets)
        logger.info("Serving tcp on %s", addrs)

        self.metrics.start_server()
        self.metrics.connected_servers.set(len(self.disserver2ROserver))

        for guild in self.guilds:
            await self.update_server_info(guild)

    # pylint: disable-next=arguments-differ
    async def on_message(self, message: discord.Message):
        if message.author == self.user:
            return

        if not message.guild:
            return

        if message.webhook_id:
            return

        self.metrics.total_messages_from_discord.inc()

        server = self.disserver2ROserver.get(message.guild.id, None)

        if not server:
            return await super().process_commands(message)

        server.message_from_discord(message)

    def listen_to_server(self, server_id: int, server: "ROServer"):
        """
        Add the server listening
        """
        self.disserver2ROserver[server_id] = server
        self.metrics.connected_servers.set(len(self.disserver2ROserver))

    def stop_listening_server(self, server_id: int):
        """
        Remove the server listening
        """
        if server_id in self.disserver2ROserver:
            del self.disserver2ROserver[server_id]
        self.metrics.connected_servers.set(len(self.disserver2ROserver))

    async def start_server(self, host, port):
        """
        Start the server
        """

        def factory():
            reader = asyncio.StreamReader(loop=self.loop)
            protocol = asyncio.StreamReaderProtocol(
                reader, SocketDataHandler.on_connect, loop=self.loop
            )
            return protocol

        return await self.loop.create_server(factory, host, port)

    async def on_guild_channel_delete(self, channel: discord.abc.GuildChannel):
        if channel.guild.id not in self.disserver2ROserver:
            return

        await self.disserver2ROserver[channel.guild.id].del_channel(channel.id)

    async def reload_server_config(self, server_id: int):
        if server_id in self.disserver2ROserver:
            await self.disserver2ROserver[server_id].reload_server_config()

    async def update_server_info(self, server: discord.Guild):
        info = ServerInfo.from_guild(server)
        await db.update_server_info(info)
