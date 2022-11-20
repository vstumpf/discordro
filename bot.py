import asyncio
import logging

import discord

from config import client_token
from models.SocketDataHandler import SocketDataHandler

from client import MyClient

# logging.basicConfig(format='%(asctime)s,%(msecs)03d %(levelname)-8s [%(filename)s:%(lineno)d] %(message)s',
#                     datefmt='%Y-%m-%d:%H:%M:%S',
#                     level=logging.INFO)

# logging.Formatter('%(asctime)s,%(msecs)03d %(levelname)-8s [%(filename)s:%(lineno)d] %(message)s',
#                   '%Y-%m-%d:%H:%M:%S')

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

discord.utils.setup_logging(level=logging.DEBUG)

client = MyClient()


async def main():
    async with client:
        await client.start(client_token)

asyncio.run(main())
