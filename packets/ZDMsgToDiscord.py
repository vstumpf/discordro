from __future__ import annotations

import logging
import struct
from typing import TYPE_CHECKING
import re

import urllib.parse
import base64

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
        self.message: bytes = bytes()
        self.my_fmt: str = self.fmt % (self.get_var_len_buffer(data) - 12)
        self.unpack()

    def unpack(self) -> None:
        _, _, self.channel, message = struct.unpack(self.my_fmt, self.data)
        self.message = message.split(b"\0", 1)[0]

    async def parse(self, ro: ROServer) -> int:
        if not self.channel:
            return 1
        if not self.message:
            return 1
        if self.channel not in ro.channels:
            ro.add_channel(self.channel, account_id=None, broadcast_only=True)

        encoding = ro.server_config.text_encoding
        if not encoding:
            encoding = "latin-1"
        fallback = "utf8"

        # decode from bytes
        msg = ""
        try:
            msg = self.message.decode(encoding)
        except UnicodeDecodeError:
            encoding = fallback
            msg = self.message.decode(fallback, errors="replace")

        msg = escape_markdown(msg)
        matches = self.iteml_regex.findall(msg)

        for match in matches:
            if ro.server_config.itemlink_url:
                link = match[0].replace('\\-', '-')
                if ro.server_config.itemlink_base64:
                    link = base64.b64encode(link.encode(encoding)).decode(encoding)
                    link = link.replace('+', '-').replace('/', '_').replace('=', '.')
                    link += "&base64=true"
                else:
                    link = urllib.parse.quote(link)
                    # this is a hack to fix discord stripping the escaped % character
                    link = re.sub(r"%25", "%2525", link)
                msg = self.iteml_regex.sub(
                    r"[<\2>](" + ro.server_config.itemlink_url + link + ")", msg, 1
                )
            else:
                msg = self.iteml_regex.sub(r"<\2>", msg, 1)
        logger.debug("Good packet! Channel: [%d] | Message: [%s]", self.channel, msg)

        ro.channels[self.channel]["messages"].append(msg)

        return 0
