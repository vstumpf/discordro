import asyncio
import typing
import gc

# handlers: typing.List["EchoHandler"] = []


class EchoHandler:
    def __init__(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        self.reader = reader
        self.writer = writer
        self.tasks: typing.Set[asyncio.Task] = set()

        self.rfifo = bytearray()
        self.wfifo = bytearray()
        print("Handler created")

    def __del__(self):
        print("Handler dying")

    @staticmethod
    async def on_connect(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        print("New connection! Creating a handler")
        handler = EchoHandler(reader, writer)
        # handlers.append(handler)

        asyncio.get_event_loop().create_task(handler.read())

        asyncio.get_event_loop().create_task(handler.write())

        asyncio.get_event_loop().create_task(handler.process())

    async def read(self):
        print("read task started")
        while not self.reader.at_eof():
            print("read loop")
            data = await self.reader.read(1024)
            self.rfifo.extend(data)
            # await asyncio.sleep(.3)
        print("read task ended")

    async def write(self):
        print("write task started")
        while not self.reader.at_eof():
            print("write loop")
            if len(self.wfifo):
                self.writer.write(self.wfifo)
                self.wfifo.clear()
                await self.writer.drain()
            await asyncio.sleep(.1)
        print("write task ended")

    async def process(self):
        """
        process bytes from rfifo
        """
        print("process task started")
        while not self.reader.at_eof():
            print("process loop")
            if len(self.rfifo):
                message = self.rfifo.decode()
                print(f"Received {message!r}!")
                print(f"Send: {message!r}")
                self.wfifo.extend(self.rfifo)
                self.rfifo.clear()
            gc.collect()
            await asyncio.sleep(.3)
        print("process task ended")


async def main():
    server = await asyncio.start_server(
        EchoHandler.on_connect, '0.0.0.0', 8080)

    addrs = ', '.join(str(sock.getsockname()) for sock in server.sockets)
    print(f'Serving on {addrs}')

    async with server:
        await server.serve_forever()

asyncio.run(main())
