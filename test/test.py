from packets import DZConnectAck, DZMsgToChannel
import binascii
import socket
import time
import select
from queue import Queue
from models.SocketData import SocketData

pkt = DZConnectAck()

print(pkt.get_header(as_string=True))

pkt.set_username('s1')
pkt.set_password('p1')
data = pkt.get_data()


sd = SocketData()
sd.connect(server_ip="127.0.0.1", server_port=35121)
sd.send_packet(pkt)
sd.do_sockets()
time.sleep(3)
sd.do_sockets()
time.sleep(3)
pkt = DZMsgToChannel()
pkt.set_username('discouser')
pkt.set_channel('#main')
pkt.set_message('It\'s from discord!')
sd.send_packet(pkt)
idx = 0
try:
    while 1:
        sd.do_sockets()
        pkt.set_message('Message #%d' % idx)
        sd.send_packet(pkt)
        idx += 1
        time.sleep(1)
except KeyboardInterrupt:
    pass
sd.close()
