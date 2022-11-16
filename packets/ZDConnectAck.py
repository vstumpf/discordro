from __future__ import annotations

import logging
import struct
from typing import TYPE_CHECKING

from . import ZDPacket

if TYPE_CHECKING:
    from models.ROServer import ROServer

logger = logging.getLogger('zd_connect_ack')


class ZDConnectAck(ZDPacket):
    header = 0xd02
    fmt = '<Hb'

    def __init__(self, data: bytearray):
        super().__init__(data)
        self.err_code = None
        self.unpack()

    def unpack(self) -> None:
        _, self.err_code = struct.unpack(self.fmt, self.data)

    def parse(self, ro: ROServer) -> int:
        if self.err_code:
            ro.sd.state = ro.sd.STATE_DISCONNECTED
            logger.info(f'Server rejected connection! Bad!')
            return 1

        ro.sd.state = ro.sd.STATE_CONNECTED
        logger.info(f'Server accepted connection! Good!')
        return 0
