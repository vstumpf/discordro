import logging
import string
import struct
import discord

import emoji

from packets.Packet import DZPacket

logger = logging.getLogger(__name__)

printable = set(string.printable)


def rem_uni(s: str) -> str:
    """Remove unprintable characters"""
    return "".join(filter(lambda x: x in printable, s))


CHAT_SIZE_MAX = 256
USERNAME_MAX = 24 - 1
# CHAT_SIZE_MAX is defined by the server
MESSAGE_MAX = CHAT_SIZE_MAX - USERNAME_MAX - 12
DISCORD_USERNAME_MAX = USERNAME_MAX - 5


class DZMsgToChannel(DZPacket):
    """
    DZ packet to send a message from the discord channel to an ingame channel
    """

    header = 0xD03
    fmt = "<HHQ24s%ss"
    fmt_len = -1

    def __init__(
        self,
        channel: int,
        author: discord.Member,
        message: str,
        encoding: str,
        use_nickname: bool,
    ):
        super().__init__()
        self.channel = channel
        self.set_username(author, use_nickname, encoding)
        self.set_message(message, encoding)

    def pack(self) -> bytes:
        pkt_len = 2 + 2 + 8 + (USERNAME_MAX + 1) + len(self.message) + 1
        my_fmt = self.fmt % (len(self.message) + 1)
        self.data = struct.pack(
            my_fmt, self.header, pkt_len, self.channel, self.username, self.message
        )
        return self.data

    def set_username(self, author: discord.Member, use_nickname: bool, encoding: str) -> None:
        """
        Set the username of the packet
        """
        username = ""
        if use_nickname:
            nick = author.display_name.encode(encoding, errors="replace")
            username = "@".encode(encoding) + nick
        else:
            username = rem_uni(author.name).encode("ascii")
            discriminator = author.discriminator.encode("ascii")
            username = username[:(USERNAME_MAX - len(discriminator) - 1)] + "#".encode("ascii") + discriminator

        username = username[:USERNAME_MAX]
        if len(username) > USERNAME_MAX:
            raise RuntimeError(
                f"Username must be no more than {USERNAME_MAX} characters"
            )
        self.username = username

    def set_message(self, msg: str, encoding: str) -> None:
        """
        Set the message of the packet
        """
        message = emoji.demojize(msg)
        message_bytes = message.encode(encoding, errors="replace")
        if len(message) > MESSAGE_MAX:
            logger.warning("Message is too long, truncating")
            message_bytes = message_bytes[:MESSAGE_MAX]
        self.message = message_bytes


    def set_channel(self, channel: int) -> None:
        """
        Set the channel of the packet
        """
        self.channel = channel
