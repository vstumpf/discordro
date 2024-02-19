import logging

import db

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class ServerConfig:
    """
    This is the configuration for a discord server
    """

    def __init__(self):
        self.itemlink_url: str | None = None
        self.log_channel: int

    async def get_config_from_db(self, server_id: int):
        logger.debug("[%d] loading server config", server_id)
        d = await db.get_server_config(server_id=server_id)
        self.itemlink_url = d.get("itemlink_url", None)
        if self.itemlink_url is not None:
            logger.debug("[%d] itemlink_url = %s", server_id, self.itemlink_url)
        self.log_channel = int(d.get("log_channel", 0))
