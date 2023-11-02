from __future__ import annotations

import logging
import struct
from typing import TYPE_CHECKING
import re

import urllib.parse

from .Packet import ZDPacket

from discord.utils import escape_markdown

if TYPE_CHECKING:
    from models.ROServer import ROServer

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class ZDMsgToDiscord(ZDPacket):
    """
    ZD packet to send a message from ingame channel to a discord channel
    """

    header = 0xD04
    fmt = "<HHQ%ds"
    fmt_len = -1

    iteml_regex = re.compile(r"!<!<(\w{5}\d\w+[^<]*)>!>!\[([^\]]*)\]")

    def __init__(self, data: bytearray):
        super().__init__(data)
        self.channel: int = 0
        self.message: str = ""
        self.my_fmt: str = self.fmt % (self.get_var_len_buffer(data) - 12)
        self.unpack()

    def unpack(self) -> None:
        _, _, self.channel, message = struct.unpack(self.my_fmt, self.data)
        try:
            self.message = message.split(b"\0", 1)[0].decode("utf8")
        except UnicodeDecodeError:
            self.message = message.split(b"\0", 1)[0].decode("latin-1")

        self.message = escape_markdown(self.message)

    async def parse(self, ro: ROServer) -> int:
        if not self.channel:
            return 1
        if not self.message:
            return 1
        if self.channel not in ro.channels:
            return 1

        matches = self.iteml_regex.findall(self.message)

        for match in matches:
            if ro.server_config.itemlink_url:
                link = urllib.parse.quote(match[0])
                # this is a hack to fix discord stripping the escaped % character
                link = re.sub(r'%25', '%2525', link)
                self.message = self.iteml_regex.sub(r'[<\2>]('+ ro.server_config.itemlink_url + link + ')', self.message, 1)
            else:
                self.message = self.iteml_regex.sub(r'<\2>', self.message, 1)
        logger.debug(
            "Good packet! Channel: [%d] | Message: [%s]", self.channel, self.message
        )

        ro.channels[self.channel]["messages"].append(self.message)

        return 0
