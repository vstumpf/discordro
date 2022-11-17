import asyncio
import logging
import time

import discord

from config import client_token
from packets import DZMsgToChannel
from models.ROServer import ROServer

# logging.basicConfig(format='%(asctime)s,%(msecs)03d %(levelname)-8s [%(filename)s:%(lineno)d] %(message)s',
#                     datefmt='%Y-%m-%d:%H:%M:%S',
#                     level=logging.INFO)

# logging.Formatter('%(asctime)s,%(msecs)03d %(levelname)-8s [%(filename)s:%(lineno)d] %(message)s',
#                   '%Y-%m-%d:%H:%M:%S')

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

discord.utils.setup_logging(level=logging.INFO)

logger.debug("HI!")

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)


ro = ROServer(client=client)
ro.load_config()


@client.event
async def on_ready():
    logger.info('We have logged in to Discord as {0.user}'.format(client))


@client.event
async def on_message(message: discord.Message):
    if message.author == client.user:
        return

    ro.message_from_discord(message=message)


async def main():
    async with client:
        client.loop.create_task(ro.watch())
        await client.start(client_token)

asyncio.run(main())
