import logging
import struct
import socket
from . import ZDPacket

logger = logging.getLogger('zd_connect_ack')


class zd_connect_ack(ZDPacket):
    header = 0xd02
    fmt = '<Hb'

    def __init__(self, data: bytearray):
        super().__init__(data)
        self.err_code = None
        self.unpack()

    def unpack(self) -> None:
        _, self.err_code = struct.unpack(self.fmt, self.data)

    def parse(self, sd) -> int:
        if self.err_code:
            sd.state = sd.STATE_DISCONNECTED
            logger.info(f'Server rejected connection! Bad!')
            return 1

        sd.state = sd.STATE_CONNECTED
        logger.info(f'Server accepted connection! Good!')
        return 0
