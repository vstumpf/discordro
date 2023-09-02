import struct

from packets.Packet import DZPacket


class DZKeepAliveAck(DZPacket):
    """
    DZ Packet to ack a keepalive packet
    """

    header = 0xD08
    fmt = "<H"

    def pack(self):
        self.data = struct.pack(self.fmt, self.header)
        return self.data
