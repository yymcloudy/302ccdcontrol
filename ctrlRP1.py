import socket
import time


client_rp1 = socket.socket()
client_rp1.connect(('192.168.33.3', 10020))
client_rp1.settimeout(0.5)

dev = 4
stat = 1

client_rp1.send(b':SOURce:DO:%d %d\n' % (dev, stat))
client_rp1.recv(1024).decode('utf-8').removesuffix('\n')
while True:
    client_rp1.send(b':SOURce:DO:%d?\n' % dev)
    res = int(client_rp1.recv(1024).decode('utf-8').removesuffix('\n'))
    if res == stat:
        break
time.sleep(0.1)

client_rp1.send(b'\n')
client_rp1.close()
