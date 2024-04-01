from __future__ import annotations

import logging
import struct
import discord
from typing import TYPE_CHECKING

from .Packet import ZDPacket

if TYPE_CHECKING:
    from models.ROServer import ROServer

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class ZDRequestMsg(ZDPacket):
    """
    ZD packet to send a request to a channel in discord
    """

    header = 0xD09
    fmt = "<HHL%ds"
    fmt_len = -1

    def __init__(self, data: bytearray):
        super().__init__(data)
        self.account_id: int = 0
        self.message: bytes = bytes()
        self.my_fmt: str = self.fmt % (self.get_var_len_buffer(data) - 8)
        self.unpack()

    def unpack(self) -> None:
        _, _, self.account_id, message = struct.unpack(self.my_fmt, self.data)
        self.message = message.split(b"\0", 1)[0]

    async def parse(self, ro: ROServer) -> int:
        if not self.account_id:
            return 1
        if not self.message:
            return 1

        encoding = ro.server_config.text_encoding
        if not encoding:
            encoding = "latin-1"
        fallback = "utf8"

        # decode from bytes
        msg = ""
        try:
            msg = self.message.decode(encoding)
        except UnicodeDecodeError:
            msg = self.message.decode(fallback, errors="replace")

        try:
            chan_id = await ro.get_request_channel_for_accountid(self.account_id)
        except discord.DiscordException:
            await ro.log_to_channel(
                "@request handling failed, here's the message: " f"{msg}"
            )
            return 0

        if chan_id not in ro.channels:
            return 1

        logger.debug(
            "Good packet! Channel: [%d] | Message: [%s]", chan_id, msg
        )

        ro.channels[chan_id]["messages"].append(msg)

        return 0
