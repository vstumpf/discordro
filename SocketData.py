import logging
import select
import socket
import struct
from typing import Any, Iterable, Union

import discord

from packets import Packet, dz_packet_dict, zd_packet_dict

logger = logging.getLogger("socketdata")


class SocketData:
    STATE_START = 0
    STATE_CONNECTING = 1
    STATE_CONNECTED = 2
    STATE_DISCONNECTED = 3

    def __init__(self, client: discord.Client, channels: Iterable[Any]):
        self.server_username = 's1'
        self.server_password = 'p1'
        self.server_ip = '127.0.0.1'
        self.server_port = 35121
        self.sock: Union[socket.socket, None] = None
        self.rfifo = bytearray()
        self.wfifo = bytearray()
        self.eof = False
        self.state = self.STATE_START
        self.client = client
        self.channels = channels
        for ch in self.channels:
            ch['messages'] = []

    def connect(self):
        self.sock = socket.socket(
            family=socket.AF_INET, type=socket.SOCK_STREAM, proto=0)
        self.sock.connect((self.server_ip, self.server_port))
        self.sock.setblocking(False)
        self.rfifo.clear()
        self.wfifo.clear()
        self.state = self.STATE_CONNECTING

    def close(self):
        if self.sock:
            logger.info('Closing connection to server')
            self.sock.close()

    def recv_to_fifo(self, length=1024):
        if not self.sock:
            return -1

        data = self.sock.recv(length, 0)

        if not data:
            logger.error('recv_to_fifo: Server closed connection')
            self.eof = True
            return -1

        self.rfifo.extend(data)

        return 0

    def send_from_fifo(self) -> int:
        if not self.sock:
            return -1

        if len(self.wfifo) == 0:
            return 0
        logger.debug('Sent packet')
        length = self.sock.send(self.wfifo, 0)

        if length < 0:
            logger.error('send_from_fifo: Server closed connection')
            self.eof = True
            return -1

        if length > 0:
            self.wfifo = self.wfifo[length:]

        return 0

    def parse_fifo(self) -> int:
        if not self.sock:
            return -1

        while len(self.rfifo) >= 2:
            cmd = Packet.parse_header(self.rfifo[:2])
            logger.debug(format(cmd, '#06x'))
            dlen = len(self.rfifo)
            logger.debug(dlen)
            cls = zd_packet_dict[cmd]
            logger.debug(cls)
            plen = cls.get_fmt_len()
            logger.debug(plen)

            if plen == -1:
                logger.debug('variable len!')
                if dlen <= 4:
                    return 0
                plen = cls.get_var_len_buffer(self.rfifo)

            logger.debug(plen)
            if plen > dlen:
                return 0

            pkt = cls(self.rfifo[:plen])
            logger.debug(pkt.get_data(as_string=True))
            if pkt.parse(self):
                self.eof = True

            self.rfifo = self.rfifo[plen:]
        return 0

    def send_packet(self, packet, pack=True):
        data = packet.get_data(pack=pack)
        logger.debug('Sending packet!')
        logger.debug(packet.get_data(as_string=True, pack=False))
        self.wfifo.extend(data)

    def do_sockets(self):
        logger.debug('Doing sockets')
        if self.eof:
            self.close()
            logger.debug('Socket is closed, ignore')
            return

        self.send_from_fifo()
        rfd, _, _ = select.select([self.sock], [], [], 0)

        for fd in rfd:
            if fd == self.sock:
                self.recv_to_fifo()

        self.send_from_fifo()

        self.parse_fifo()
        logger.debug('Done sockets')
