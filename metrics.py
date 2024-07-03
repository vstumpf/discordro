
import logging
from threading import Thread
from wsgiref.simple_server import WSGIServer
from prometheus_client import start_http_server, Counter, Gauge

logger = logging.getLogger(__name__)

class Metrics:
    server: WSGIServer
    thread: Thread

    server_labels = ["server_id",]

    messages_from_discord = Counter(
        name="messages_from_discord",
        documentation="Messages sent from discord server",
        labelnames=server_labels)

    total_messages_from_discord = Counter(
        name="total_messages_from_discord",
        documentation="All the messages from the discord server"
    )

    connected_servers = Gauge(
        name="connected_servers",
        documentation="The count of connected servers"
    )

    def __init__(self):
        pass

    def start_server(self):
        self.server, self.thread = start_http_server(7852)
        logger.info("Started Prometheus Metrics server")

    def stop_server(self):
        self.server.shutdown()
        self.thread.join()

    def make_server_labels(self, **kwargs):
        d = {}
        for label in self.server_labels:
            if label not in kwargs:
                raise RuntimeError("Not all server labels are present")
            d[label] = kwargs[label]

        return d
