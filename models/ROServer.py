import asyncio
import logging
import re

import discord

import config
from packets import DZConnect, DZMsgToChannel

from .SocketData import SocketData

logger = logging.getLogger(__name__)


class ROServer:
    """
    This is a class for an RO server
    This contains configuration and the socket with the tcp connection
    """

    def __init__(self, *, client: discord.Client):
        self.sd = SocketData(ro=self)
        self.ip: str = ''
        self.port: int = 0
        self.client = client

    def connect(self) -> None:
        try:
            self.sd.connect(server_ip=config.server_ip, server_port=config.server_port)
        except Exception:
            logger.exception("Failed to connect to server")
        login_pkt = DZConnect()
        login_pkt.set_username(self.username)
        login_pkt.set_password(self.password)
        self.sd.send_packet(login_pkt)

    def load_config(self) -> None:
        self.channels = config.channels
        for ch in self.channels:
            ch['messages'] = []
        self.ip = config.server_ip
        self.port = config.server_port
        self.username = config.server_username
        self.password = config.server_password

    async def run(self) -> None:
        logger.debug('checking socket')
        self.sd.do_sockets()
        for ch in self.channels:
            logger.debug('checking channel')
            chn = self.client.get_channel(ch['id'])
            if not chn or not isinstance(chn, discord.TextChannel):
                break
            logger.debug(ch)
            for m in ch['messages']:
                logger.debug(m)
                await chn.send(m)
            ch['messages'] = []
        logger.debug('checked sockets')

    async def watch(self) -> None:
        while not self.client.is_closed():
            if self.sd.state == SocketData.STATE_CONNECTED:
                await self.run()
                await asyncio.sleep(5)
                continue
            elif self.sd.state == SocketData.STATE_CONNECTING:
                logger.debug('Still connecting to server...')
                self.sd.do_sockets()
                await asyncio.sleep(5)
                continue
            elif self.sd.state == SocketData.STATE_START:
                logger.info('Connecting to server...')
                self.connect()
                continue
            elif self.sd.state == SocketData.STATE_DISCONNECTED:
                logger.info('Socket is disconnected, reconnecting...')
                self.connect()
                continue

    def message_from_discord(self, message: discord.Message):
        if not message.content:
            return

        for ch in self.channels:
            if message.channel.id == ch['id']:
                pkt = DZMsgToChannel()
                pkt.set_channel(ch['name'])
                pkt.set_message(self.process_message_content(message.clean_content))
                pkt.set_username(message.author.name, message.author.discriminator)
                self.sd.send_packet(pkt)
                break

    @staticmethod
    def process_message_content(content: str):
        """
        This converts the emojis from <:growlithe:1042611971620610099> to :growlithe:
        """
        content = re.sub(r'<(:[a-zA-Z0-9]*:)\d+>', r'\1', content)
        return content
