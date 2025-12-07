import socket
import time

client = socket.socket()
client.connect(('192.168.33.2', 10030))
client.settimeout(0.5)

print('cmd :STATus:COOLermode 0')

client.send(b':STATus:COOLermode 0\n')
client.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client.send(b':STATus:COOLermode?\n')
    if client.recv(1024).decode('utf-8').removesuffix('\n') == '0':
        print('recv :STATus:COOLermode 0')
        break
    time.sleep(0.05)

print('cmd :STATus:OPERation OFF')

client.send(b':STATus:OPERation OFF\n')
client.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client.send(b':STATus:OPERation?\n')
    if client.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
        print('recv :STATus:OPERation OFF')
        break
    time.sleep(0.05)

client.send(b'\n')
client.close()
