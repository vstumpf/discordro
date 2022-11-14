import socket
import struct
from typing import Union

from packets import DZPacket


class DZConnect(DZPacket):
    fmt = '<H24s24slH'
    header = 0x0d01

    def __init__(self):
        self.username = ""
        self.password = ""
        self.ip = 0
        self.port = 0

    def pack(self):
        self.data = struct.pack(self.fmt, self.header, self.username, self.password, self.ip, self.port)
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

    def set_ip(self, ip: Union[str, None] = None) -> None:
        if not ip:
            ip = socket.gethostbyname(socket.gethostname())
        self.ip = struct.unpack("<I", socket.inet_aton(ip))[0]

    def set_port(self, port) -> None:
        self.port = port
