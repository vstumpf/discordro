import struct

from packets.Packet import DZPacket


class DZKeepAliveAck(DZPacket):
    header = 0xd08
    fmt = '<H'

    def pack(self):
        self.data = struct.pack(self.fmt, self.header)
        return self.data
