import struct
from typing import List

from packets.Packet import DZPacket


class DZChannelConfAck(DZPacket):
    header = 0xd06
    fmt = '<HHH'

    def __init__(self, channels: List[int]):
        self.channels = channels

    def pack(self):
        count = len(self.channels)
        self.my_fmt = DZChannelConfAck.fmt + 'Q' * count

        self.data = struct.pack(self.my_fmt, self.header, struct.calcsize(self.my_fmt), count, *self.channels)
        return self.data
