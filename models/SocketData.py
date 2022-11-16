from __future__ import annotations

import logging
import select
import socket
import struct
from typing import TYPE_CHECKING, Any, Iterable, Union

import discord

if TYPE_CHECKING:
    from .ROServer import ROServer

from packets import DZPacket, Packet, zd_packet_dict

logger = logging.getLogger(__name__)


class SocketData:
    STATE_START = 0
    STATE_CONNECTING = 1
    STATE_CONNECTED = 2
    STATE_DISCONNECTED = 3

    def __init__(self, *, ro: ROServer):
        self.sock = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM, proto=0)
        self.rfifo = bytearray()
        self.wfifo = bytearray()
        self.eof = False
        self.state = SocketData.STATE_START
        self.ro = ro

    def connect(self, *, server_ip: str, server_port: int):
        if self.state == SocketData.STATE_DISCONNECTED:
            # then this was a closed socket, we need to re-open
            logger.debug("recreating socket")
            self.sock = socket.socket(family=socket.AF_INET, type=socket.SOCK_STREAM, proto=0)
        self.sock.connect((server_ip, server_port))
        self.sock.setblocking(False)
        self.rfifo.clear()
        self.wfifo.clear()
        self.eof = False
        self.state = SocketData.STATE_CONNECTING

    def close(self):
        if self.state == SocketData.STATE_DISCONNECTED:
            return
        logger.info('Closing connection to server')
        self.sock.close()
        self.state = SocketData.STATE_DISCONNECTED

    def recv_to_fifo(self, length=1024) -> int:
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
        logger.debug('Sending packet')
        length = self.sock.send(self.wfifo, 0)
        logger.debug(f'Sent {length} bytes')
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
            logger.debug(pkt.get_datastr())
            if pkt.parse(self.ro):
                self.eof = True
                return 1

            self.rfifo = self.rfifo[plen:]
        return 0

    def send_packet(self, packet: DZPacket, pack=True):
        data = packet.get_data(pack=pack)
        # logger.debug('Sending packet!')
        # logger.debug(f'Packet len is {len(data)}\n {packet.get_datastr(pack=False)}')
        self.wfifo.extend(data)

    def do_sockets(self):
        logger.debug('Doing sockets')
        if self.eof:
            self.close()
            logger.debug('Socket is closed, ignore')
            return

        if self.send_from_fifo():
            self.on_eof()
            return

        rfd, _, _ = select.select([self.sock], [], [], 0)

        for fd in rfd:
            if fd == self.sock:
                if self.recv_to_fifo():
                    self.on_eof()
                    return

        if self.send_from_fifo():
            self.on_eof()
            return

        self.parse_fifo()
        logger.debug('Done sockets')

    def on_eof(self):
        self.close()
        logger.debug('Socket received EOF, close')
