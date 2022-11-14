from __future__ import annotations

from typing import Type

from . import *

dz_packet_dict: dict[int, Type[DZPacket]] = {
    DZConnect.header: DZConnect,
    DZMsgToChannel.header: DZMsgToChannel
}

zd_packet_dict: dict[int, Type[ZDPacket]] = {
    ZDConnectAck.header: ZDConnectAck,
    ZDMsgToDiscord.header: ZDMsgToDiscord,
}
