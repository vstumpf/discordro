import asyncio
import logging
import re
import time
from typing import TYPE_CHECKING
import gc

import discord

import config
from packets import DZConnectAck, DZMsgToChannel
from packets.Packet import ZDPacket

if TYPE_CHECKING:
    from .SocketDataHandler import SocketDataHandler
    from client import MyClient

logger = logging.getLogger(__name__)


class ROServer:
    """
    This is a class for an RO server
    This contains configuration and the socket with the tcp connection
    """

    STATE_NEW = 0
    STATE_AUTHENTICATED = 1  # loading channels
    STATE_ACTIVE = 2
    STATE_CLOSED = 3

    def __init__(self, *, socket_data: "SocketDataHandler", client: "MyClient"):
        self.client = client
        self.sd = socket_data
        self.state = ROServer.STATE_NEW
        self.channels = {}

    def __del__(self):
        logger.info("Deleting ROServer")

    def check_token(self, server_id: int, token: str) -> bool:
        """
        Validate token and server_id
        True on success, False on failure
        """

        logger.info(f"Server logging in with id {server_id} and token {token}")

        self.channels = config.channels
        for ch in self.channels:
            ch['messages'] = []
            ch['next_send_time'] = time.time()
            self.client.listen_to_channel(ch['id'], self)
        return True

    async def run(self) -> None:
        # logger.debug('checking socket')
        for ch in self.channels:
            # logger.debug('checking channel')
            if not ch['messages']:
                continue
            current_time = time.time()
            if current_time < ch['next_send_time']:
                continue
            chn = self.client.get_channel(ch['id'])
            if not chn or not isinstance(chn, discord.TextChannel):
                continue
            s = '\n'.join(ch['messages'])
            await chn.send(s, suppress_embeds=True)
            ch['next_send_time'] = current_time + 1
            ch['messages'] = []
        # logger.debug('checked sockets')

    def message_from_discord(self, message: discord.Message):
        if self.state != ROServer.STATE_ACTIVE:
            return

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

    def parse_packet(self, packet: ZDPacket) -> int:
        """
        Parse the packet.
        Returns 0 on success, 1 on failure.
        """
        if packet.parse(self):
            return 1

        return 0

    def on_close(self) -> None:
        logger.info("Closing ROServer")
        for ch in self.channels:
            self.client.stop_listening_channel(ch['id'])

    def add_channel(self, channel_id: int) -> int:
        """
        Try to add channel

        Return 0 on success, 1 on failure
        """
        logger.debug(f"Adding channel {channel_id}!")
        return 0
