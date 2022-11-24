from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from .DZKeepAliveAck import DZKeepAliveAck
from .Packet import ZDPacket

from models.ROServer import ROServer

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class ZDKeepAlive(ZDPacket):
    fmt = '<H'
    header = 0x0d07

    def __init__(self, data: bytearray):
        super().__init__(data)

    def unpack(self) -> None:
        pass

    async def parse(self, ro: ROServer) -> int:
        logger.debug("Keep alive from server")
        ro.sd.send_packet(DZKeepAliveAck())

        return 0
