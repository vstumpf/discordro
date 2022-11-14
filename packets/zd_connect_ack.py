import logging
import struct
import socket
from . import ZDPacket

logger = logging.getLogger('zd_connect_ack')


class zd_connect_ack(ZDPacket):
    header = 0xd02
    fmt = '<Hb'

    def __init__(self, data):
        self.err_code = None
        self.data = data
        self.unpack()

    def unpack(self):
        _, self.err_code = struct.unpack(self.fmt, self.data)

    def parse(self, sd):
        if self.err_code:
            sd.state = sd.STATE_DISCONNECTED
            logger.info(f'Server rejected connection! Bad!')
            return 1
        else:
            sd.state = sd.STATE_CONNECTED
            logger.info(f'Server accepted connection! Good!')
            return 0
