import logging
import re
import time
from typing import TYPE_CHECKING

import db
import discord

from packets.DZMsgToChannel import DZMsgToChannel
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
        self.server_id = 0

    def __del__(self):
        logger.info("Deleting ROServer")

    async def check_token(self, server_id: int, token: str) -> bool:
        """
        Validate token and server_id
        True on success, False on failure
        """

        logger.info(f"Server logging in with id {server_id} and token {token}")

        guild = self.client.get_guild(server_id)
        if not guild:
            logger.error(f"Server with id {server_id} does not exist!?")
            return False

        members = guild.member_count
        if not members:
            logger.error(f"Guild member count failed for {server_id}, assuming 0")
            members = 0

        err_code = await db.check_token(server_id, members, token)

        if err_code == 0:
            self.server_id = server_id
            return True

        if err_code == 1:
            logger.error(f"Token is not valid for {server_id}")
        elif err_code == 2:
            logger.error(f"Server ID doesn't match for {server_id}!")
        elif err_code == 3:
            # special case, ignore this error for now
            logger.error(f"Members limit exceeded for {server_id}, ignoring error")
            self.server_id = server_id
            return True
        return False

    async def run(self) -> None:
        # logger.debug('checking socket')
        for id, ch in self.channels.items():
            # logger.debug('checking channel')
            if not ch['messages']:
                continue
            current_time = time.time()
            if current_time < ch['next_send_time']:
                continue
            chn = self.client.get_channel(id)
            if not chn or not isinstance(chn, discord.TextChannel):
                continue
            s = '\n'.join(ch['messages'])
            await chn.send(s, suppress_embeds=True, allowed_mentions=discord.AllowedMentions.none())
            ch['next_send_time'] = current_time + 1
            ch['messages'] = []
        # logger.debug('checked sockets')

    def message_from_discord(self, message: discord.Message):
        if self.state != ROServer.STATE_ACTIVE:
            return

        if not message.content:
            return

        if message.channel.id not in self.channels:
            # this should already be checked, but make sure
            return

        pkt = DZMsgToChannel(message.channel.id, message.author.name, message.author.discriminator,
                             self.process_message_content(message.clean_content), )
        self.sd.send_packet(pkt)

    @staticmethod
    def process_message_content(content: str):
        """
        This converts the emojis from <:growlithe:1042611971620610099> to :growlithe:
        """
        content = re.sub(r'<(:[a-zA-Z0-9]*:)\d+>', r'\1', content)
        return content

    async def parse_packet(self, packet: ZDPacket) -> int:
        """
        Parse the packet.
        Returns 0 on success, 1 on failure.
        """
        if await packet.parse(self):
            return 1

        return 0

    def on_close(self) -> None:
        logger.info("Closing ROServer")
        for ch_id in self.channels:
            self.client.stop_listening_channel(ch_id)

    def add_channel(self, channel_id: int) -> int:
        """
        Try to add channel

        Return 0 on success, 1 on failure
        """

        chn = self.client.get_channel(channel_id)

        if not chn or not isinstance(chn, discord.TextChannel):
            logger.warning(f'channel with id {channel_id} not found')
            return 1

        if chn.guild.id != self.server_id:
            logger.warning(f'channel with id {channel_id} not in server {self.server_id}')
            return 1

        logger.info(f"Adding channel {channel_id}!")

        self.channels[channel_id] = {
            'messages': [],
            'next_send_time': time.time(),
        }
        self.client.listen_to_channel(channel_id, self)
        return 0
