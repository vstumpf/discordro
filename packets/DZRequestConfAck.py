import struct

from packets.Packet import DZPacket


class DZRequestConfAck(DZPacket):
    """
    DZ packet to ack the request conf
    """

    header = 0xD0C
    fmt = "<HH"

    def __init__(self, errcode: int):
        super().__init__()
        self.errcode = errcode

    def pack(self):
        self.data = struct.pack(self.fmt, self.header, self.errcode)
        return self.data
