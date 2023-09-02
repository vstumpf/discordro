"""Module for DZChannelConfAck"""
import struct
from typing import List

from packets.Packet import DZPacket


class DZChannelConfAck(DZPacket):
    """
    DZ packet to ack the channel conf
    """

    header = 0xD06
    fmt = "<HHH"

    def __init__(self, channels: List[int]):
        super().__init__()
        self.channels = channels

    def pack(self):
        count = len(self.channels)
        my_fmt = DZChannelConfAck.fmt + "Q" * count

        self.data = struct.pack(
            my_fmt, self.header, struct.calcsize(my_fmt), count, *self.channels
        )
        return self.data
