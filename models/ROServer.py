import logging
import re
import time
import urllib.parse
from typing import TYPE_CHECKING, Any, Union, List
import discord

import db

from models.ServerConfig import ServerConfig
from models.Features import get_features_from_db, FeatureEnum

from packets.DZMsgToChannel import DZMsgToChannel
from packets.DZRequestResponse import DZRequestResponse
from packets.Packet import ZDPacket

if TYPE_CHECKING:
    from .SocketDataHandler import SocketDataHandler
    from client import MyClient
    from metrics import Metrics

logger = logging.getLogger(__name__)


class ROServer:
    """
    This is a class for an RO server
    This contains configuration and the socket with the tcp connection
    """

    STATE_NEW = 0
    STATE_AUTHENTICATED = 1  # loading channels
    STATE_ACTIVE = 2
    STATE_CLOSED = 3

    def __init__(self, *, socket_data: "SocketDataHandler", client: "MyClient", metrics: "Metrics"):
        self.client = client
        self.sd = socket_data
        self.state = ROServer.STATE_NEW
        self.channels: dict[int, dict[str, Any]] = {}
        self.server_id = 0
        self.request_category = 0
        self.is_premium = False
        self.features: List[FeatureEnum] = []
        self.server_config: ServerConfig = ServerConfig()
        self.metrics = metrics

    def __del__(self):
        logger.info("Deleting ROServer")

    async def check_token(self, server_id: int, token: str) -> bool:
        """
        Validate token and server_id
        True on success, False on failure
        """

        logger.info("Server logging in with id %d and token %s", server_id, token)

        guild = self.client.get_guild(server_id)
        if not guild:
            logger.error("Server with id %d does not exist!?", server_id)
            return False

        members = guild.member_count
        if not members:
            logger.error("Guild member count failed for %d, assuming 0", server_id)
            members = 0

        err_code, _ = await db.check_token(server_id, members, token)

        if err_code == 0:
            self.server_id = server_id
            self.features = await get_features_from_db(server_id)

            await self.fetch_request_channels()
            await self.server_config.get_config_from_db(server_id=server_id)
            return True

        if err_code == 1:
            logger.error("Token is not valid for %d", server_id)
        elif err_code == 2:
            logger.error("Server ID doesn't match for %d!", server_id)
        elif err_code == 3:
            logger.error("Members limit exceeded for %d", server_id)
        return False

    async def run(self) -> None:
        """
        asyncio callback for run, the main loop
        """
        for channel_id, ch in self.channels.items():
            if not ch["messages"]:
                continue

            await self.send_messages_to_discord_channel(channel_id)

    async def send_messages_to_discord_channel(self, channel_id: int):
        ch_config = self.server_config.get_channel(channel_id)

        if ch_config.use_webhook:
            try:
                await self.send_messages_via_webhook(channel_id)
            except:
                logger.exception("Webhook failed, sending normally")
                await self.send_messages_via_send(channel_id)
        else:
            # send messages normally
            await self.send_messages_via_send(channel_id)

    async def send_messages_via_webhook(self, channel_id: int):
        # first check for webhook
        chn = self.client.get_channel(channel_id)
        if not chn or not isinstance(chn, discord.TextChannel):
            return
        webhooks = await chn.webhooks()
        for webhook in webhooks:
            if webhook.name != "TrogBotWebhook":
                continue
            server_avatar_url = self.server_config.avatar_url
            for msg in self.channels[channel_id]["messages"]:
                split_s = msg.split(" : ", 1)
                if len(split_s) > 1:
                    avatar_url = discord.utils.MISSING
                    if server_avatar_url:
                        avatar_url = server_avatar_url + urllib.parse.quote(split_s[0])
                    await webhook.send(
                        split_s[1],
                        username=split_s[0],
                        avatar_url=avatar_url,
                    )
                else:
                    await webhook.send(msg)
            self.channels[channel_id]["messages"] = []

    async def send_messages_via_send(self, channel_id: int):
        ch = self.channels[channel_id]
        current_time = time.time()
        if current_time < ch["next_send_time"]:
            return
        chn = self.client.get_channel(channel_id)
        if not chn or not isinstance(chn, discord.TextChannel):
            return
        s = "\n".join(ch["messages"])
        await chn.send(
            s, suppress_embeds=True, allowed_mentions=discord.AllowedMentions.none()
        )
        ch["next_send_time"] = current_time + 1
        ch["messages"] = []

    def message_from_discord(self, message: discord.Message):
        """
        Called on every message from a discord channel
        """
        if self.state != ROServer.STATE_ACTIVE:
            return

        self.metrics.messages_from_discord.labels(**self.get_server_labels()).inc()

        if not message.content:
            return

        if message.channel.id not in self.channels:
            # this should already be checked, but make sure
            return

        if self.channels[message.channel.id].get("broadcast_only", False):
            # if we only broadcast to discord, then don't listen to the channels here
            return

        if "request" in self.channels[message.channel.id]:
            msg = "%s: %s" % (
                message.author.display_name,
                message.clean_content,
            )

            encoding = self.server_config.text_encoding
            if not encoding:
                encoding = "utf8"
            pkt = DZRequestResponse(
                self.channels[message.channel.id]["request"],
                self.process_message_content(msg),
                encoding,
            )
        else:
            encoding = self.server_config.text_encoding
            if not encoding:
                encoding = "utf8"
            pkt = DZMsgToChannel(
                message.channel.id,
                message.author,
                self.process_message_content(message.clean_content),
                encoding,
                self.server_config.use_nickname,
            )
        self.sd.send_packet(pkt)

    @staticmethod
    def process_message_content(content: str):
        """
        This converts the emojis from <:growlithe:1042611971620610099> to :growlithe:
        """
        content = re.sub(r"<(:[a-zA-Z0-9]*:)\d+>", r"\1", content)
        return content

    async def parse_packet(self, packet: ZDPacket) -> int:
        """
        Parse the packet.
        Returns 0 on success, 1 on failure.
        """
        if await packet.parse(self):
            return 1

        return 0

    def on_close(self) -> None:
        """
        Called when the server connection is closed
        """
        logger.info("Closing ROServer")
        self.client.stop_listening_server(self.server_id)

    def add_channel(self, channel_id: int, account_id: Union[int, None] = None, broadcast_only: bool = False) -> int:
        """
        Try to add channel

        If

        Return 0 on success, 1 on failure
        """

        chn = self.client.get_channel(channel_id)

        if not chn or not isinstance(chn, discord.TextChannel):
            logger.warning("channel with id %d not found", channel_id)
            return 1

        if chn.guild.id != self.server_id:
            logger.warning(
                "channel with id %d not in server %d", channel_id, self.server_id
            )
            return 1

        logger.info("Adding channel %d!", channel_id)

        self.channels[channel_id] = {
            "messages": [],
            "next_send_time": time.time(),
            "broadcast_only": broadcast_only
        }

        if account_id:
            self.channels[channel_id]["request"] = account_id

        self.client.listen_to_server(self.server_id, self)
        return 0

    async def set_request_category(self, category_id: int) -> int:
        """
        Check the request category, if it exists, have perms, etc
        0 - ok
        1 - chn doesn't exist
        2 - chn not in guild
        3 - chn not a category
        4 - we don't have manage channel permissions
        5 - you aint premium
        """
        if FeatureEnum.REQUEST_CATEGORIES not in self.features:
            return 5

        chn = self.client.get_channel(category_id)
        if not chn:
            return 1

        if not isinstance(chn, discord.CategoryChannel):
            return 3

        if chn.guild.id != self.server_id:
            return 2

        guild = self.client.get_guild(self.server_id)
        if not guild:
            return 4

        if not chn.permissions_for(guild.me).manage_channels:
            return 4

        self.request_category = category_id
        return 0

    async def get_request_channel_for_accountid(self, account_id: int) -> int:
        """
        Find request channel for account id. If not exists, create a channel and return channel id
        """
        chan_id = await db.get_request_channel_for_accountid(self.server_id, account_id)
        if chan_id:
            return chan_id

        guild = self.client.get_guild(self.server_id)
        if not guild:
            return 0

        category = guild.get_channel(self.request_category)
        if not category or not isinstance(category, discord.CategoryChannel):
            return 0

        try:
            chan_id = (
                await guild.create_text_channel(
                    name=str(account_id),
                    category=category,
                    reason="Creating channel for request",
                )
            ).id
        except discord.Forbidden:
            await self.log_to_channel(
                "Failed to create a new channel for request. "
                "There is a maximum of 50 channels in a category, you might have to delete some."
            )
            raise

        await db.set_request_channel_for_accountid(self.server_id, account_id, chan_id)

        self.add_channel(chan_id, account_id=account_id)
        return chan_id

    async def fetch_request_channels(self):
        """
        Fetch all request channels, add them to listening
        """
        logger.debug("Trying to fetch channels for server %d", self.server_id)
        channels = await db.get_all_channels_for_server(self.server_id)
        for channel_id, account_id in channels:
            logger.debug("Channel [%d], AccountId[%d]", channel_id, account_id)
            if not self.client.get_channel(channel_id):
                logger.debug("\tDoes not exist")
                await db.del_channel(self.server_id, channel_id)
                continue
            self.add_channel(channel_id, account_id)

    async def del_channel(self, channel_id: int):
        if channel_id not in self.channels:
            return

        del self.channels[channel_id]

        await db.del_channel(self.server_id, channel_id)

    async def reload_server_config(self):
        await self.server_config.get_config_from_db(server_id=self.server_id)

    async def log_to_channel(self, message: str):
        if not self.server_config.log_channel:
            return

        chn = self.client.get_channel(self.server_config.log_channel)
        if not chn or not isinstance(chn, discord.TextChannel):
            return

        await chn.send(message)

    def get_server_labels(self):
        return self.metrics.make_server_labels(server_id=self.server_id)
