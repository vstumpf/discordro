import asyncio
import logging
import discord
import discord.ext.commands

import db

from typing import TYPE_CHECKING

from models.SocketDataHandler import SocketDataHandler


if TYPE_CHECKING:
    from models.ROServer import ROServer


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class MyClient(discord.ext.commands.Bot):

    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!?!", intents=intents)

        self.channel2server: dict[int, ROServer] = {}

    async def on_ready(self):
        logger.info(f"We have logged into discord as {self.user}")

        await db.create_table()

        SocketDataHandler.client = self
        server = await self.start_server('0.0.0.0', 7851)
        addrs = ', '.join(str(sock.getsockname()) for sock in server.sockets)
        logger.info(f'Serving tcp on {addrs}')

    async def on_message(self, message: discord.Message):
        if message.author == self.user:
            return

        server = self.channel2server.get(message.channel.id, None)

        if not server:
            return await super().process_commands(message)

        server.message_from_discord(message)

    def listen_to_channel(self, channel_id: int, server: "ROServer"):
        self.channel2server[channel_id] = server

    def stop_listening_channel(self, channel_id: int):
        del self.channel2server[channel_id]

    async def start_server(self, host, port):
        def factory():
            reader = asyncio.StreamReader(loop=self.loop)
            protocol = asyncio.StreamReaderProtocol(reader, SocketDataHandler.on_connect, loop=self.loop)
            return protocol

        return await self.loop.create_server(factory, host, port)
