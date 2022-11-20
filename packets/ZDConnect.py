from __future__ import annotations

import logging
import struct
from typing import TYPE_CHECKING

from . import ZDPacket
from . import DZConnectAck

from models.ROServer import ROServer

logger = logging.getLogger(__name__)


class ZDConnect(ZDPacket):
    fmt = '<H24s24s'
    header = 0x0d01

    def __init__(self, data: bytearray):
        super().__init__(data)
        self.username = ""
        self.token = ""
        self.unpack()

    def unpack(self) -> None:
        _, self.username, self.token = struct.unpack(self.fmt, self.data)

    def parse(self, ro: ROServer) -> int:
        if ro.state != ROServer.STATE_NEW:
            logger.warning(f'Client sent connect packet while already connected')
            return 1

        # TODO: load username and token to load config
        if not ro.load_config(self.username, self.token):
            logger.warning(f'Invalid connection attempt! Bad!')
            ro.state = ROServer.STATE_CLOSED
            ro.sd.send_packet(DZConnectAck(error_code=1))
            return 1

        logger.info(f'Valid connection, accepted! Good!')
        ro.state = ROServer.STATE_AUTHENTICATED
        ro.sd.send_packet(DZConnectAck(error_code=0))

        return 0
