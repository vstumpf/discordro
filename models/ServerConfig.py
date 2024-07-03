import logging
import db

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def str2bool(v: str) -> bool:
    return v.lower() in ("true", "1", "yes")


class ChannelConfig:
    def __init__(self):
        self.use_webhook: bool = False

    @staticmethod
    def from_dict(cd: dict[str, str]) -> "ChannelConfig":
        config = ChannelConfig()
        config.use_webhook = str2bool(cd.get("use_webhook", "False"))
        logger.debug("use_webhook is %s", config.use_webhook)
        return config


class ServerConfig:
    """
    This is the configuration for a discord server
    """

    def __init__(self):
        self.itemlink_url: str | None = None
        self.itemlink_base64: bool = False
        self.avatar_url: str | None = None
        self.log_channel: int
        self.text_encoding: str | None = None
        self.use_nickname: bool = False
        self.channels: dict[int, ChannelConfig] = {}

    async def get_config_from_db(self, server_id: int):
        logger.debug("[%d] loading server config", server_id)
        d = await db.get_server_config(server_id=server_id)

        self.itemlink_url = d.get("itemlink_url", None)
        if self.itemlink_url is not None:
            logger.debug("[%d] itemlink_url = %s", server_id, self.itemlink_url)

        self.itemlink_base64 = str2bool(d.get("itemlink_base64", "False"))

        self.log_channel = int(d.get("log_channel", 0))

        self.avatar_url = d.get("avatar_url", None)
        if self.avatar_url is not None:
            logger.debug("[%d] avatar_url = %s", server_id, self.avatar_url)

        self.use_nickname = str2bool(d.get("use_nickname", "False"))

        self.text_encoding = d.get("text_encoding", None)

        ccs = await db.get_channel_configs(server_id)
        for chan_id in ccs.keys():
            logger.debug("[%d] loading channel config [%s]", server_id, chan_id)
            self.channels[int(chan_id)] = ChannelConfig.from_dict(ccs[chan_id])

    def get_channel(self, channel_id: int) -> ChannelConfig:
        if channel_id not in self.channels:
            self.channels[channel_id] = ChannelConfig()
        return self.channels[channel_id]
