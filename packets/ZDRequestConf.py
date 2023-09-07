from __future__ import annotations

import logging
import struct

from models.ROServer import ROServer

from .Packet import ZDPacket
from .DZRequestConfAck import DZRequestConfAck


logger = logging.getLogger(__name__)


class ZDRequestConf(ZDPacket):
    """
    ZD packet from the server to send a Request config
    """

    fmt = "<HQ"
    header = 0x0D0B

    def __init__(self, data: bytearray):
        super().__init__(data)
        self.category = 0

        self.unpack()

    def unpack(self) -> None:
        _, self.category = struct.unpack(self.fmt, self.data)

    async def parse(self, ro: ROServer) -> int:
        errcode = await ro.set_request_category(self.category)

        ro.sd.send_packet(DZRequestConfAck(errcode))
        return 0
