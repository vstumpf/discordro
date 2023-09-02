import struct

from packets.Packet import DZPacket


class DZConnectAck(DZPacket):
    """
    DZ packet to ack a new connection
    """

    header = 0xD02
    fmt = "<Hb"

    def __init__(self, error_code):
        super().__init__()
        self.error_code = error_code

    def pack(self):
        self.data = struct.pack(self.fmt, self.header, self.error_code)
        return self.data
