import logging
import struct
import socket
from . import ZDPacket

logger = logging.getLogger('zd_connect_ack')


class zd_msg_to_discord(ZDPacket):
    header = 0xd04
    fmt = '<HH20s%ds'
    fmt_len = -1

    def __init__(self, data):
        self.channel = None
        self.message = None
        self.data = data
        self.my_fmt = self.fmt % (self.get_var_len_buffer(data) - 24)
        self.unpack()

    def unpack(self):
        _, _, self.channel, self.message = struct.unpack(self.my_fmt, self.data)
        self.channel = self.channel.split(b'\0', 1)[0].decode('utf8')
        self.message = self.message.split(b'\0', 1)[0].decode('utf8')

    def parse(self, sd):
        if not self.channel:
            return 1
        if not self.message:
            return 1

        logger.debug(f'Good packet! Channel: [{self.channel}] | Message: {self.message}')
        for ch in sd.channels:
            if ch['name'] == self.channel:
                ch['messages'].append(self.message)
                # sd.client.get_channel(ch['id']).send(self.message)
                break
