# Packets!
|Header|Name|Source|Destination|Description|
|-|-|-|-|-|
|0xD01|ZDConnect|MapServer|Discord|Initial connection request|
|0xD02|DZConnectAck|Discord|MapServer|Response to connect request|
|0xD03|DZMsgToChannel|Discord|MapServer|A message from discord channel to map server|
|0xD04|ZDMsgToDiscord|MapServer|Discord|A message from map server to channel|
|0xD05|ZDChannelConf|MapServer|Discord|The configuration the map server has to discord|
|0xD06|DZChannelConfAck|Discord|Server|Acking channel configuration|
|0xD07|ZDKeepAlive|Server|Discord|A keepalive packet|
|0xD08|DZKeepAliveAck|Discord|Server|Ack keep alive|
|0xD09|ZDRequestMsg|Server|Discord|A request came in, forward to specific request channel|
|0xD0A|DZRequestResponse|Discord|Server|Someone chatted in request channel, send back to char|
|0xD0B|ZDRequestConf|MapServer|Discord|The request configuration the map server has to discord|
|0xD0C|DZRequestConfAck|Discord|Server|Acking request configuration|