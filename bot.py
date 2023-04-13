import asyncio
import logging

import discord
from discord.ext import commands

import db

from config import client_token

from client import MyClient

# logging.basicConfig(
# format='%(asctime)s,%(msecs)03d %(levelname)-8s [%(filename)s:%(lineno)d] %(message)s',
#                     datefmt='%Y-%m-%d:%H:%M:%S',
#                     level=logging.INFO)

# logging.Formatter('%(asctime)s,%(msecs)03d %(levelname)-8s [%(filename)s:%(lineno)d] %(message)s',
#                   '%Y-%m-%d:%H:%M:%S')

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

discord.utils.setup_logging(level=logging.DEBUG)

logging.getLogger('discord.gateway').setLevel(logging.INFO)
logging.getLogger('discord.client').setLevel(logging.INFO)
logging.getLogger('discord.http').setLevel(logging.INFO)
logging.getLogger('aiosqlite').setLevel(logging.INFO)
# logging.getLogger('discord.webhook.async_').setLevel(logging.INFO)

client = MyClient()


@client.command()
@commands.is_owner()
async def generate_token(ctx, server_id: str, max_member: int):
    """
    Generate a token for a certain server_id
    """
    token = await db.generate_token(int(server_id), max_member)
    await ctx.send(f"token is {token}")


async def main():
    """
    Main function
    """
    async with client:
        await client.start(client_token)

asyncio.run(main())
