from __future__ import annotations

from typing import Type

from . import DZConnectAck, DZPacket, ZDPacket, DZMsgToChannel, ZDConnect, ZDMsgToDiscord

dz_packet_dict: dict[int, Type[DZPacket]] = {
    DZConnectAck.header: DZConnectAck,
    DZMsgToChannel.header: DZMsgToChannel
}

zd_packet_dict: dict[int, Type[ZDPacket]] = {
    ZDConnect.header: ZDConnect,
    ZDMsgToDiscord.header: ZDMsgToDiscord,
}
