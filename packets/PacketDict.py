from __future__ import annotations

from typing import Type

from . import DZConnectAck, DZPacket, ZDPacket, DZMsgToChannel, DZChannelConfAck, ZDConnect, ZDMsgToDiscord, ZDChannelConf

dz_packet_dict: dict[int, Type[DZPacket]] = {
    DZConnectAck.header: DZConnectAck,
    DZMsgToChannel.header: DZMsgToChannel,
    DZChannelConfAck.header: DZChannelConfAck,
}

zd_packet_dict: dict[int, Type[ZDPacket]] = {
    ZDConnect.header: ZDConnect,
    ZDMsgToDiscord.header: ZDMsgToDiscord,
    ZDChannelConf.header: ZDChannelConf,
}
