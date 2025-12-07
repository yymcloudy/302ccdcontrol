import socket
import time
import matplotlib.pyplot as plt
import numpy as np
from skimage.feature import peak_local_max

from Data import *
from CVIONS import *


def get_image():
    repeats = 10
    image_list = np.zeros((repeats, height, width))

    for i in range(repeats):
        client_ccd.send(b':SOURce:IMAGe:SINGlescan:DATA?\n')
        recv = ''
        while True:
            recv += client_ccd.recv(100000).decode('utf-8')
            if recv.endswith('\n'):
                break
            time.sleep(0.01)

        image_list[i, :, :] = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(height, width)

    return np.mean(image_list, 0)


def move_to(axis, pos):
    client_esp.send(b':SOURce:POS:%d %.5f\n' % (axis, pos))
    client_esp.recv(1024).decode('utf-8').removesuffix('\n')
    while True:
        client_esp.send(b':SOURce:POS:%d?\n' % axis)
        pos_now = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))
        if abs(pos_now - pos) < 1e-5:
            break
    time.sleep(1)


def move_by(axis, pos_incre):
    client_esp.send(b':SOURce:POS:%d?\n' % axis)
    pos_now = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))
    move_to(axis, pos_now + pos_incre)


def image_show(image):
    plt.clf()
    plt.imshow(image, cmap='gray')
    plt.tight_layout()
    plt.axis('off')
    plt.ion()
    plt.pause(0.1)
    plt.ioff()


client_ccd = socket.socket()
client_ccd.connect(('192.168.33.2', 10030))
client_ccd.settimeout(0.5)

client_esp = socket.socket()
client_esp.connect(('192.168.33.6', 10022))
client_esp.settimeout(0.5)

print('cmd :SOURce:POS:2?')
client_esp.send(b':SOURce:POS:2?\n')
yi = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))
print('recv :SOURce:POS:2 %.5f' % yi)

print('cmd :STATus:LOOP:SINGlescan ON')
client_ccd.send(b':STATus:LOOP:SINGlescan ON\n')
client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
while True:
    client_ccd.send(b':STATus:LOOP:SINGlescan?\n')
    if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
        print('recv :STATus:LOOP:SINGlescan ON')
        break
    time.sleep(0.05)

client_ccd.send(b':SOURce:IMAGe:SINGlescan:WIDTH?\n')
width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))
client_ccd.send(b':SOURce:IMAGe:SINGlescan:HEIGHT?\n')
height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

figID = 1
plt.figure(figID, figsize=(20, 2))

t0 = time.time()
image = get_image()
image_show(image)
np.save("CCDData\\MonitorIons_%s.npy" % tnow(), image)

while True:
    if not plt.fignum_exists(figID):
        break

    if time.time() - t0 > 30:
        t0 = time.time()
        image = get_image()
        image_show(image)
        np.save("CCDData\\MonitorIons_%s.npy" % tnow(), image)

print('cmd :STATus:LOOP:SINGlescan OFF')
client_ccd.send(b':STATus:LOOP:SINGlescan OFF\n')
client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
while True:
    client_ccd.send(b':STATus:LOOP:SINGlescan?\n')
    if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
        print('recv :STATus:LOOP:SINGlescan OFF')
        break

client_ccd.send(b'\n')
client_ccd.close()

client_esp.send(b'\n')
client_esp.close()
