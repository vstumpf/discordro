from __future__ import annotations

import logging

from models.ROServer import ROServer

from .DZKeepAliveAck import DZKeepAliveAck
from .Packet import ZDPacket


logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class ZDKeepAlive(ZDPacket):
    """
    ZD Packet from server to keep connection alive
    """

    fmt = "<H"
    header = 0x0D07

    def unpack(self) -> None:
        pass

    async def parse(self, ro: ROServer) -> int:
        logger.debug("Keep alive from server")
        ro.sd.send_packet(DZKeepAliveAck())

        return 0
