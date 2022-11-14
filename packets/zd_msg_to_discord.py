import logging
import struct
import socket
from . import ZDPacket

logger = logging.getLogger('zd_connect_ack')


class zd_msg_to_discord(ZDPacket):
    header = 0xd04
    fmt = '<HH20s%ds'
    fmt_len = -1

    def __init__(self, data: bytearray):
        super().__init__(data)
        self.channel: str = ''
        self.message: str = ''
        self.my_fmt: str = self.fmt % (self.get_var_len_buffer(data) - 24)
        self.unpack()

    def unpack(self) -> None:
        _, _, channel, message = struct.unpack(self.my_fmt, self.data)
        self.channel = channel.split(b'\0', 1)[0].decode('utf8')
        self.message = message.split(b'\0', 1)[0].decode('utf8')

    def parse(self, sd) -> int:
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
        return 0
