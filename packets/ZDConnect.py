from __future__ import annotations

import logging
import struct

from models.ROServer import ROServer

from .Packet import ZDPacket
from .DZConnectAck import DZConnectAck


logger = logging.getLogger(__name__)


class ZDConnect(ZDPacket):
    """
    ZD Packet from server wanting to connect
    """

    fmt = "<HQ33s"
    header = 0x0D01

    def __init__(self, data: bytearray):
        super().__init__(data)
        self.server_id = 0
        self.token = ""
        self.unpack()

    def unpack(self) -> None:
        _, self.server_id, token = struct.unpack(self.fmt, self.data)
        self.token = token.split(b"\0", 1)[0].decode("utf8")

    async def parse(self, ro: ROServer) -> int:
        if ro.state != ROServer.STATE_NEW:
            logger.warning("Client sent connect packet while already connected")
            return 1

        if not await ro.check_token(self.server_id, self.token):
            logger.warning("Invalid connection attempt! Bad!")
            ro.state = ROServer.STATE_CLOSED
            ro.sd.send_packet(DZConnectAck(error_code=1))
            return 1

        logger.info("Valid connection, accepted! Good!")
        ro.state = ROServer.STATE_AUTHENTICATED
        ro.sd.send_packet(DZConnectAck(error_code=0))

        return 0
