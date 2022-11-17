import logging
import string
import struct

from . import DZPacket

logger = logging.getLogger(__name__)

printable = set(string.printable)


def rem_uni(s: str) -> str:
    """Remove unprintable characters"""
    return ''.join(filter(lambda x: x in printable, s))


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
        self.pkt_len = 2 + 2 + 20 + 24 + len(self.message) + 1
        self.my_fmt = self.fmt % (len(self.message) + 1)
        self.data = struct.pack(
            self.my_fmt, self.header, self.pkt_len, self.channel, self.username, self.message)
        return self.data

    def set_username(self, uname: str, discri: str) -> None:
        username = rem_uni(uname).encode('ascii')
        discriminator = discri.encode('ascii')

        # truncate username to 18
        username = username[:18] + '#'.encode('ascii') + discriminator
        if len(username) > 23:
            raise RuntimeError('Username must be no more than 23 characters')
        self.username = username

    def set_message(self, msg: str) -> None:
        message = rem_uni(msg).encode('ascii')
        if len(message) > 254:
            logger.warn('Message is too long, truncating')
            message = message[:254]
        self.message = message

    def set_channel(self, chn: str) -> None:
        channel = rem_uni(chn).encode('ascii')
        if len(channel) > 19:
            raise RuntimeError('Channel must be no more than 19 characters')
        self.channel = channel
