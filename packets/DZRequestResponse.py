import logging
import string
import struct

import emoji

from packets.Packet import DZPacket

logger = logging.getLogger(__name__)

printable = set(string.printable)


def rem_uni(s: str) -> str:
    """Remove unprintable characters"""
    return "".join(filter(lambda x: x in printable, s))


CHAT_SIZE_MAX = 256


class DZRequestResponse(DZPacket):
    """
    DZ packet to send a message from the discord channel to an ingame channel
    """

    header = 0xD0A
    fmt = "<HHL%ss"
    fmt_len = -1

    def __init__(self, account_id: int, message: str, encoding: str):
        super().__init__()
        self.account_id = account_id
        self.set_message(message, encoding)

    def pack(self) -> bytes:
        pkt_len = 2 + 2 + 4 + len(self.message) + 1
        my_fmt = self.fmt % (len(self.message) + 1)
        self.data = struct.pack(
            my_fmt, self.header, pkt_len, self.account_id, self.message
        )
        return self.data

    def set_message(self, msg: str, encoding: str) -> None:
        """
        Set the message of the packet
        """
        message = rem_uni(emoji.demojize(msg)).encode(encoding, errors="replace")
        if len(message) > CHAT_SIZE_MAX:
            logger.warning("Message is too long, truncating")
            message = message[:CHAT_SIZE_MAX]
        self.message = message
