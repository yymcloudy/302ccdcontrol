import socket
import time
import matplotlib.pyplot as plt
from Data import *

client = socket.socket()
client.connect(('192.168.33.2', 10030))
client.settimeout(0.5)

print('cmd :STATus:LOOP:SINGlescan ON')

client.send(b':STATus:LOOP:SINGlescan ON\n')
client.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client.send(b':STATus:LOOP:SINGlescan?\n')
    if client.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
        print('recv :STATus:LOOP:SINGlescan ON')
        break
    time.sleep(0.05)

client.send(b':SOURce:IMAGe:SINGlescan:WIDTH?\n')
width = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
client.send(b':SOURce:IMAGe:SINGlescan:HEIGHT?\n')
height = int(client.recv(1024).decode('utf-8').removesuffix('\n'))

# repeats = 50
repeats = 200
data = np.zeros((repeats, height, width))

figID = 1
plt.figure(figID, figsize=(20, 2))
for i in range(repeats):
    if not plt.fignum_exists(figID):
        break

    client.send(b':SOURce:IMAGe:SINGlescan:DATA?\n')
    recv = ''
    while True:
        recv += client.recv(100000).decode('utf-8')
        if recv.endswith('\n'):
            break
        time.sleep(0.01)
    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(height, width)

    data[i, :, :] = image

    plt.clf()
    plt.imshow(image, cmap='gray')
    plt.tight_layout()
    plt.axis('off')
    plt.ion()
    plt.pause(0.1)
    plt.ioff()
    # plt.show()

np.save("CCDData\\SingleScan.npy", data)
np.save("CCDData\\SingleScan_%s.npy" % tnow(), data)

print('cmd :STATus:LOOP:SINGlescan OFF')

client.send(b':STATus:LOOP:SINGlescan OFF\n')
client.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client.send(b':STATus:LOOP:SINGlescan?\n')
    if client.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
        print('recv :STATus:LOOP:SINGlescan OFF')
        break

client.send(b'\n')
client.close()
