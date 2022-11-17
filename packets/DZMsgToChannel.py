import logging
import string
import struct

from . import DZPacket

logger = logging.getLogger(__name__)

printable = set(string.printable)


def rem_uni(s: str) -> str:
    """Remove unprintable characters"""
    return ''.join(filter(lambda x: x in printable, s))


CHAT_SIZE_MAX = 256
USERNAME_MAX = 24 - 1
CHANNEL_MAX = 20 - 1
# CHAT_SIZE_MAX is defined by the server
MESSAGE_MAX = CHAT_SIZE_MAX - USERNAME_MAX - CHANNEL_MAX - 4
DISCORD_USERNAME_MAX = USERNAME_MAX - 5


class DZMsgToChannel(DZPacket):
    header = 0xd03
    fmt = '<HH20s24s%ss'
    fmt_len = -1

    def __init__(self):
        self.pkt_len: int = 0
        self.channel: bytes = b''
        self.username: bytes = b''
        self.message: bytes = b''
        self.my_fmt: str = ''

    def pack(self) -> bytes:
        self.pkt_len = 2 + 2 + (CHANNEL_MAX + 1) + (USERNAME_MAX + 1) + len(self.message) + 1
        self.my_fmt = self.fmt % (len(self.message) + 1)
        self.data = struct.pack(
            self.my_fmt, self.header, self.pkt_len, self.channel, self.username, self.message)
        return self.data

    def set_username(self, uname: str, discri: str) -> None:
        username = rem_uni(uname).encode('ascii')
        discriminator = discri.encode('ascii')

        # truncate username to DISCORD_USERNAME_MAX
        username = username[:DISCORD_USERNAME_MAX] + '#'.encode('ascii') + discriminator
        if len(username) > USERNAME_MAX:
            raise RuntimeError(f'Username must be no more than {USERNAME_MAX} characters')
        self.username = username

    def set_message(self, msg: str) -> None:
        message = rem_uni(msg).encode('ascii')
        if len(message) > MESSAGE_MAX:
            logger.warn('Message is too long, truncating')
            message = message[:MESSAGE_MAX]
        self.message = message

    def set_channel(self, chn: str) -> None:
        channel = rem_uni(chn).encode('ascii')
        if len(channel) > CHANNEL_MAX:
            raise RuntimeError(f'Channel must be no more than {CHANNEL_MAX} characters')
        self.channel = channel
