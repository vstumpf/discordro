from __future__ import annotations


import struct
from abc import ABC, abstractmethod
from typing import Union, TYPE_CHECKING

if TYPE_CHECKING:
    from models.ROServer import ROServer


class Packet(ABC):
    """
    Abstract class for a packet
    """

    header: int = 0
    fmt: str = ""
    fmt_len: int = 0

    def __init__(self):
        self.data: bytes = b""

    def get_header(self, *, as_string=False) -> Union[int, str]:
        """
        return the header either as a string or int
        """
        if as_string:
            return format(self.header, "#06x")
        return self.header

    @classmethod
    def parse_header(cls, buffer) -> int:
        """
        Unpack the header
        """
        return struct.unpack("<H", buffer)[0]

    @classmethod
    def get_var_len_buffer(cls, buffer: bytes) -> int:
        """
        Unpack the variable length buffer
        """
        return struct.unpack("<HH", buffer[:4])[1]

    def get_var_len(self) -> int:
        """
        Get the variable length of the packet
        """
        return self.get_var_len_buffer(self.data)

    @staticmethod
    def iscntrl(c) -> bool:
        """
        Return whether or not the character is a control character
        """
        # c = ord(c)
        if (c >= 0 and c <= 0x1F) or c == 0x7F:
            return True
        return False

    @staticmethod
    def data_str(buffer: bytes) -> str:
        """
        Return the data as a formatted string
        """
        i = 0
        s = "    00 01 02 03 04 05 06 07 08 09 0A 0B 0C 0D 0E 0F    0123456789ABCDEF\n"
        asc = ""
        buf = ""
        for i, c in enumerate(buffer):
            asc += "." if Packet.iscntrl(c) else str(chr(c))
            buf += f"{c:02X} "
            if (i % 16) == 15:
                s += f"{i // 16:03X} {buf}   {asc}\n"
                asc = ""
                buf = ""
        if i % 16 != 0:
            s += f"{i // 16:03X} {buf:-48s}   {asc:-16s}\n"
        return s


class DZPacket(Packet):
    """
    Base class of a DZ Packet
    """

    @abstractmethod
    def pack(self) -> bytes:
        """
        Virtual func for packing into the buffer
        """

    def get_data(self, *, pack=True) -> bytes:
        """
        Get the data from the packet in bytes
        """
        if pack:
            self.pack()
        return self.data

    def get_datastr(self, *, pack=True) -> str:
        """
        Get the data from the packet in a string
        """
        if pack:
            self.pack()
        return self.data_str(self.data)


class ZDPacket(Packet):
    """
    Base class for ZDPacket
    """

    def __init__(self, data: bytearray):
        super().__init__()
        self.data: bytearray = data

    @abstractmethod
    def unpack(self) -> None:
        """
        Virtual method for unpacking struct into values
        """

    @abstractmethod
    async def parse(self, ro: ROServer) -> int:
        """
        Returns 0 on success, 1 on failure
        """

    def get_data(self) -> bytes:
        """
        Return the data as bytes
        """
        return self.data

    def get_datastr(self) -> str:
        """
        Return the data as a string
        """
        return self.data_str(self.data)

    @classmethod
    def get_fmt_len(cls) -> int:
        """
        Get the length from the format string. Returns -1 if variable-length
        """
        if cls.fmt_len == -1:
            return cls.fmt_len
        return struct.calcsize(cls.fmt)
