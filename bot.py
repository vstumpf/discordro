import asyncio
import logging
import time

import discord

from config import *
from packets import DZConnect, DZMsgToChannel
from SocketData import SocketData

# logging.basicConfig(format='%(asctime)s,%(msecs)03d %(levelname)-8s [%(filename)s:%(lineno)d] %(message)s',
#                     datefmt='%Y-%m-%d:%H:%M:%S',
#                     level=logging.INFO)

# logging.Formatter('%(asctime)s,%(msecs)03d %(levelname)-8s [%(filename)s:%(lineno)d] %(message)s',
#                   '%Y-%m-%d:%H:%M:%S')

logger = logging.getLogger('discord')
logger.setLevel(logging.INFO)

discord.utils.setup_logging(level=logging.INFO)

logger.debug("HI!")

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)
sd = SocketData(client=client, channels=channels)
sd.connect(server_ip=server_ip, server_port=server_port)

login_pkt = DZConnect()
login_pkt.set_username(server_username)
login_pkt.set_password(server_password)
sd.send_packet(login_pkt)

while sd.state == SocketData.STATE_CONNECTING:
    logger.debug('attempting connection!')
    sd.do_sockets()
    time.sleep(1)


async def check_sockets():
    await client.wait_until_ready()
    while not client.is_closed():
        logger.debug('checking sockets')
        sd.do_sockets()
        for ch in sd.channels:
            logger.debug('checking channel')
            chn = client.get_channel(ch['id'])
            if not chn or not isinstance(chn, discord.TextChannel):
                break
            logger.debug(ch)
            for m in ch['messages']:
                logger.debug(m)
                await chn.send(m)
            ch['messages'] = []
        logger.debug('checked sockets')
        await asyncio.sleep(5)


@client.event
async def on_ready():
    logger.info('We have logged in to Discord as {0.user}'.format(client))


@client.event
async def on_message(message: discord.Message):
    if message.author == client.user:
        return

    for ch in channels:
        if message.channel.id == ch['id']:
            pkt = DZMsgToChannel()
            pkt.set_channel(ch['name'])
            pkt.set_message(message.content)
            pkt.set_username(message.author.name, message.author.discriminator)
            sd.send_packet(pkt)
            break


async def main():
    async with client:
        client.loop.create_task(check_sockets())
        await client.start(client_token)

asyncio.run(main())
