import asyncio
import typing
import gc
import logging

from config import client_token

import discord

discord.utils.setup_logging(level=logging.INFO)

client = discord.Client(intents=discord.Intents.default())

logger = logging.getLogger()
logger.setLevel(logging.INFO)


class EchoHandler:
    def __init__(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        self.reader = reader
        self.writer = writer
        self.tasks: typing.Set[asyncio.Task] = set()

        self.rfifo = bytearray()
        self.wfifo = bytearray()
        logger.info("Handler created")

    def __del__(self):
        logger.info("Handler dying")

    @staticmethod
    async def on_connect(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        logger.info("New connection! Creating a handler")
        handler = EchoHandler(reader, writer)
        # handlers.append(handler)

        asyncio.get_event_loop().create_task(handler.read())

        asyncio.get_event_loop().create_task(handler.write())

        asyncio.get_event_loop().create_task(handler.process())

    async def read(self):
        logger.info("read task started")
        while not self.reader.at_eof():
            logger.info("read loop")
            data = await self.reader.read(1024)
            self.rfifo.extend(data)
            # await asyncio.sleep(.3)
        logger.info("read task ended")

    async def write(self):
        logger.info("write task started")
        while not self.reader.at_eof():
            if len(self.wfifo):
                self.writer.write(self.wfifo)
                self.wfifo.clear()
                await self.writer.drain()
            await asyncio.sleep(0.1)
        logger.info("write task ended")

    async def process(self):
        """
        process bytes from rfifo
        """
        logger.info("process task started")
        while not self.reader.at_eof():
            if len(self.rfifo):
                message = self.rfifo.decode()
                logger.info(f"Received {message!r}!")
                logger.info(f"Send: {message!r}")
                self.wfifo.extend(self.rfifo)
                self.rfifo.clear()
            gc.collect()
            await asyncio.sleep(0.3)
        logger.info("process task ended")


@client.event
async def on_ready():
    def factory():
        reader = asyncio.StreamReader(loop=client.loop)
        protocol = asyncio.StreamReaderProtocol(
            reader, EchoHandler.on_connect, loop=client.loop
        )
        return protocol

    server = await client.loop.create_server(factory, "0.0.0.0", 12345)

    addrs = ", ".join(str(sock.getsockname()) for sock in server.sockets)
    logger.info(f"Serving tcp on {addrs}")


async def main():
    async with client:
        await client.start(client_token)


asyncio.run(main())
