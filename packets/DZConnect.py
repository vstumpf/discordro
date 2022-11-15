import struct
from typing import Union

from packets import DZPacket


class DZConnect(DZPacket):
    fmt = '<H24s24s'
    header = 0x0d01

    def __init__(self):
        self.username = ""
        self.password = ""

    def pack(self):
        self.data = struct.pack(self.fmt, self.header, self.username, self.password)
        return self.data

    def set_username(self, uname: str) -> None:
        username = uname.encode('ascii')
        if len(username) > 23:
            raise RuntimeError('Username must be no more than 23 characters')
        self.username = username

    def set_password(self, passwd: str) -> None:
        password = passwd.encode('ascii')
        if len(password) > 23:
            raise RuntimeError('Password must be no more than 23 characters')
        self.password = password
