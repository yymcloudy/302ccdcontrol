import socket
import time

client = socket.socket()
client.connect(('192.168.33.2', 10030))
client.settimeout(0.5)

print('cmd :STATus:OPERation ON')

client.send(b':STATus:OPERation ON\n')
client.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client.send(b':STATus:OPERation?\n')
    if client.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
        print('recv :STATus:OPERation ON')
        break
    time.sleep(0.05)

print('cmd :STATus:COOLermode 1')

client.send(b':STATus:COOLermode 1\n')
client.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client.send(b':STATus:COOLermode?\n')
    if client.recv(1024).decode('utf-8').removesuffix('\n') == '1':
        print('recv :STATus:COOLermode 1')
        break
    time.sleep(0.05)

client.send(b'\n')
client.close()
