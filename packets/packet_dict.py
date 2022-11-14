from __future__ import annotations
from typing import Type
from . import *


dz_packet_dict: dict[int, Type[DZPacket]] = {
    dz_connect.header: dz_connect,
    dz_msg_to_channel.header: dz_msg_to_channel
}

zd_packet_dict: dict[int, Type[ZDPacket]] = {
    zd_connect_ack.header: zd_connect_ack,
    zd_msg_to_discord.header: zd_msg_to_discord,
}
