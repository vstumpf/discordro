import asyncio
import gc
import logging

import discord

from typing import TYPE_CHECKING

from packets import DZPacket, Packet, zd_packet_dict

from .ROServer import ROServer
if TYPE_CHECKING:
    from client import MyClient

logger = logging.getLogger(__name__)


class SocketDataHandler:

    client: "MyClient"

    @staticmethod
    async def on_connect(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        logger.info("New connection! Creating a handler")
        handler = SocketDataHandler(reader, writer, SocketDataHandler.client)

        asyncio.get_event_loop().create_task(handler.read())
        asyncio.get_event_loop().create_task(handler.write())
        asyncio.get_event_loop().create_task(handler.process())

    def __init__(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter, client: "MyClient"):
        self.reader = reader
        self.writer = writer

        self.rfifo = bytearray()
        self.wfifo = bytearray()

        self.ro = ROServer(socket_data=self, client=client)

    async def read(self):
        while not self.reader.at_eof():
            data = await self.reader.read(1024)
            self.rfifo.extend(data)

    async def write(self):
        while not self.reader.at_eof():
            if len(self.wfifo):
                self.writer.write(self.wfifo)
                self.wfifo.clear()
                await self.writer.drain()
            await asyncio.sleep(.1)

    async def process(self):
        """
        process bytes from rfifo
        """
        while not self.reader.at_eof():
            while len(self.rfifo) >= 2:
                cmd = Packet.parse_header(self.rfifo[:2])
                total_len = len(self.rfifo)
                cls = zd_packet_dict[cmd]
                packet_len = cls.get_fmt_len()

                if packet_len == -1:
                    logger.debug('variable length packet')
                    if total_len <= 4:
                        break
                    packet_len = cls.get_var_len_buffer(self.rfifo)

                if packet_len > total_len:
                    break

                packet = cls(self.rfifo[:packet_len])
                logger.debug(packet.get_datastr())
                self.rfifo = self.rfifo[packet_len:]

                if self.ro.parse_packet(packet):
                    self.writer.close()
                    await self.writer.wait_closed()

            await self.ro.run()
            await asyncio.sleep(.3)
        logger.info("Finished process()")

    def send_packet(self, packet: DZPacket, pack=True):
        data = packet.get_data(pack=pack)
        self.wfifo.extend(data)

    async def close(self):
        self.writer.close()
        await self.writer.wait_closed()
