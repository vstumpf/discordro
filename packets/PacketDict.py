from __future__ import annotations

from typing import Type

from .DZConnectAck import DZConnectAck
from .DZChannelConfAck import DZChannelConfAck
from .DZKeepAliveAck import DZKeepAliveAck
from .DZMsgToChannel import DZMsgToChannel

from .ZDChannelConf import ZDChannelConf
from .ZDConnect import ZDConnect
from .ZDKeepAlive import ZDKeepAlive
from .ZDMsgToDiscord import ZDMsgToDiscord
from .Packet import DZPacket, ZDPacket

dz_packet_dict: dict[int, Type[DZPacket]] = {
    DZConnectAck.header: DZConnectAck,
    DZMsgToChannel.header: DZMsgToChannel,
    DZChannelConfAck.header: DZChannelConfAck,
    DZKeepAliveAck.header: DZKeepAliveAck,
}

zd_packet_dict: dict[int, Type[ZDPacket]] = {
    ZDConnect.header: ZDConnect,
    ZDMsgToDiscord.header: ZDMsgToDiscord,
    ZDChannelConf.header: ZDChannelConf,
    ZDKeepAlive.header: ZDKeepAlive,
}
