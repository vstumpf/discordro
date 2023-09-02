from __future__ import annotations

import logging
import struct

from models.ROServer import ROServer

from .Packet import ZDPacket
from .DZChannelConfAck import DZChannelConfAck


logger = logging.getLogger(__name__)


class ZDChannelConf(ZDPacket):
    """
    ZD packet from the server to send a channel config
    """

    fmt = "<HHH"
    header = 0x0D05
    fmt_len = -1

    def __init__(self, data: bytearray):
        super().__init__(data)
        self.length = 0
        self.count = 0
        self.channels = []
        self.unpack()

    def unpack(self) -> None:
        _, self.length, self.count = struct.unpack(
            self.fmt, self.data[: struct.calcsize(self.fmt)]
        )
        for i in range(self.count):
            self.channels.append(struct.unpack_from("Q", self.data, 6 + i * 8)[0])

    async def parse(self, ro: ROServer) -> int:
        if ro.state != ROServer.STATE_AUTHENTICATED:
            logger.warning("Client sent packet without authenticating")
            return 1

        bad_channels = []

        for channel in self.channels:
            if ro.add_channel(channel):
                logger.warning("Channel doesn't exist!?")
                bad_channels.append(channel)

        ro.state = ROServer.STATE_ACTIVE
        ro.sd.send_packet(DZChannelConfAck(bad_channels))

        return 0
