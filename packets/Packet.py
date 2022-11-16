from __future__ import annotations


import struct
from abc import ABC, abstractmethod
from binascii import hexlify
from typing import Union, TYPE_CHECKING

if TYPE_CHECKING:
    from models.ROServer import ROServer


class Packet(ABC):
    header: int = 0
    fmt: str = ''
    fmt_len: int = 0

    def __init__(self):
        self.data: bytes = b''

    def get_header(self, *, as_string=False) -> Union[int, str]:
        if as_string:
            return format(self.header, '#06x')
        return self.header

    @classmethod
    def parse_header(cls, buffer) -> int:
        return struct.unpack('<H', buffer)[0]

    @classmethod
    def get_var_len_buffer(cls, buffer: bytes) -> int:
        return struct.unpack('<HH', buffer[:4])[1]

    def get_var_len(self) -> int:
        return self.get_var_len_buffer(self.data)

    @staticmethod
    def iscntrl(c) -> bool:
        # c = ord(c)
        if (c >= 0 and c <= 0x1f) or c == 0x7f:
            return True
        return False

    @staticmethod
    def data_str(buffer: bytes) -> str:
        i = 0
        s = '    00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F    0123456789ABCDEF\n'
        asc = ''
        buf = ''
        for i in range(len(buffer)):
            c = buffer[i]
            asc += '.' if Packet.iscntrl(c) else str(chr(c))
            buf += '%02X ' % c
            if (i % 16) == 15:
                s += ('%03X %s   %s' % (i // 16, buf, asc)) + '\n'
                asc = ''
                buf = ''
        if i % 16 != 0:
            s += ('%03X %-48s   %-16s' % (i // 16, buf, asc)) + '\n'
        return s


class DZPacket(Packet):
    @abstractmethod
    def pack(self) -> bytes:
        pass

    def get_data(self, *, pack=True) -> bytes:
        if pack:
            self.pack()
        return self.data

    def get_datastr(self, *, pack=True) -> str:
        if pack:
            self.pack()
        return self.data_str(self.data)


class ZDPacket(Packet):

    def __init__(self, data: bytearray):
        self.data: bytearray = data

    @abstractmethod
    def unpack(self) -> None:
        pass

    @abstractmethod
    def parse(self, ro: ROServer) -> int:
        """
        Returns 0 on success, 1 on failure
        """
        pass

    def get_data(self) -> bytes:
        return self.data

    def get_datastr(self) -> str:
        return self.data_str(self.data)

    @classmethod
    def get_fmt_len(cls) -> int:
        if cls.fmt_len == -1:
            return cls.fmt_len
        return struct.calcsize(cls.fmt)
