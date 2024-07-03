import asyncio
import logging

import struct

from typing import TYPE_CHECKING

from packets.Packet import DZPacket, Packet
from packets.PacketDict import zd_packet_dict

from .ROServer import ROServer

if TYPE_CHECKING:
    from client import MyClient

logger = logging.getLogger(__name__)


class SocketDataHandler:
    """
    SocketDataHandler is the socket wrapper
    One server = one SocketDataHandler
    """

    client: "MyClient"

    @staticmethod
    async def on_connect(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """
        What we call on connect
        """
        logger.debug(
            "New connection from %s! Creating a handler",
            writer.get_extra_info("peername"),
        )
        handler = SocketDataHandler(reader, writer, SocketDataHandler.client)

        asyncio.get_event_loop().create_task(handler.read())
        asyncio.get_event_loop().create_task(handler.write())
        asyncio.get_event_loop().create_task(handler.process())

    def __init__(
        self,
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
        client: "MyClient",
    ):
        self.reader = reader
        self.writer = writer

        self.rfifo = bytearray()
        self.wfifo = bytearray()

        self.ro = ROServer(socket_data=self, client=client, metrics=client.metrics)

    async def read(self):
        """
        asyncio callback for read
        """
        while self.should_run():
            try:
                data = await self.reader.read(1024)
            except ConnectionResetError as e:
                logger.debug(
                    "Received ConnectionResetError for server %d", self.ro.server_id
                )
                self.mark_for_close()
                return
            # logger.debug(f"read {len(data)} bytes!")
            self.rfifo.extend(data)

    async def write(self):
        """
        asyncio callback for write
        """
        while self.should_run():
            if len(self.wfifo):
                self.writer.write(self.wfifo)
                self.wfifo.clear()
                await self.writer.drain()
            await asyncio.sleep(0.1)

        # run the send one last time, in case there's an error
        if len(self.wfifo):
            self.writer.write(self.wfifo)
            self.wfifo.clear()
            await self.writer.drain()

    async def process(self):
        """
        process bytes from rfifo
        """
        while self.should_run():
            while len(self.rfifo) >= 2:
                cmd = Packet.parse_header(self.rfifo[:2])
                total_len = len(self.rfifo)
                if cmd not in zd_packet_dict:
                    self.mark_for_close()
                    break
                cls = zd_packet_dict[cmd]
                packet_len = cls.get_fmt_len()

                if packet_len == -1:
                    # logger.debug('variable length packet')
                    if total_len <= 4:
                        break
                    packet_len = cls.get_var_len_buffer(self.rfifo)

                if packet_len > total_len:
                    break

                try:
                    packet = cls(self.rfifo[:packet_len])
                except struct.error:
                    self.mark_for_close()
                    break
                # logger.debug(packet.get_datastr())
                self.rfifo = self.rfifo[packet_len:]

                if await self.ro.parse_packet(packet):
                    self.mark_for_close()
                    break

            await self.ro.run()
            await asyncio.sleep(0.3)
        logger.debug("Finished process()")
        await self.close()

    def send_packet(self, packet: DZPacket, pack=True):
        """
        Add a packet to the wfifo queue
        This will eventually send the packet
        """
        data = packet.get_data(pack=pack)
        self.wfifo.extend(data)

    async def close(self):
        """
        asyncio callback on close
        """
        if not self.ro:
            return
        logger.debug("Closing handler for %s!", self.writer.get_extra_info("peername"))
        self.writer.close()
        try:
            await self.writer.wait_closed()
        except ConnectionResetError:
            pass
        self.ro.on_close()
        del self.ro

    def should_run(self):
        """
        The check to see if we should continue the connection or not
        """
        if self.reader.at_eof():
            return False

        if not self.ro or self.ro.state == ROServer.STATE_CLOSED:
            return False
        return True

    def mark_for_close(self):
        """
        Mark the connection for closing
        """
        if self.ro:
            self.ro.state = ROServer.STATE_CLOSED
