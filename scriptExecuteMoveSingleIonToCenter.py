import socket
import time
import matplotlib.pyplot as plt
from Data import *
from CVIONS import *


xp_tar = 30
zp_tar = 512-100

max_move_p = 50

CCDPixelCoeff = data['CCDPixelCoeff']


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


def image_show():
    plt.clf()
    plt.imshow(image, cmap='gray')
    plt.tight_layout()
    plt.axis('off')
    plt.ion()
    plt.pause(0.1)
    plt.ioff()


def move_to(axis, pos):
    client_esp.send(b':SOURce:POS:%d %.5f\n' % (axis, pos))
    client_esp.recv(1024).decode('utf-8').removesuffix('\n')
    while True:
        client_esp.send(b':SOURce:POS:%d?\n' % axis)
        pos_now = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))
        if abs(pos_now - pos) < 1e-5:
            break
    time.sleep(0.1)


def move_by(axis, pos_incre):
    client_esp.send(b':SOURce:POS:%d?\n' % axis)
    pos_now = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))
    move_to(axis, pos_now + pos_incre)


client_ccd = socket.socket()
client_ccd.connect(('192.168.33.2', 10030))
client_ccd.settimeout(0.5)

client_esp = socket.socket()
client_esp.connect(('192.168.33.6', 10022))
client_esp.settimeout(0.5)

print('cmd :SOURce:POS:1?')
client_esp.send(b':SOURce:POS:1?\n')
x0 = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))
print('recv :SOURce:POS:1 %.5f' % x0)

print('cmd :SOURce:POS:3?')
client_esp.send(b':SOURce:POS:3?\n')
z0 = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))
print('recv :SOURce:POS:3 %.5f' % z0)

print('cmd :STATus:LOOP:SINGlescan ON')
client_ccd.send(b':STATus:LOOP:SINGlescan ON\n')
client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
while True:
    client_ccd.send(b':STATus:LOOP:SINGlescan?\n')
    if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
        print('recv :STATus:LOOP:SINGlescan ON')
        break
    time.sleep(0.05)

t0 = datetime.now()
while True:
    client_ccd.send(b':SOURce:IMAGe:SINGlescan:TIME?\n')
    recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
    if datetime.strptime(recv, '%Y-%m-%d %H:%M:%S.%f') > t0:
        break

client_ccd.send(b':SOURce:IMAGe:SINGlescan:WIDTH?\n')
width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))
client_ccd.send(b':SOURce:IMAGe:SINGlescan:HEIGHT?\n')
height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

figID = 1
plt.figure(figID, figsize=(20, 2))

abs_move_dis = 0.

while abs_move_dis < 1:
    image = get_image()
    image_show()

    para_cv = CVIONS_FAST(image, threshold=0.4)
    zp = para_cv[0, 1]

    if abs(zp_tar - zp) < 1:
        break

    if abs(zp_tar - zp) > max_move_p:
        pos_incre = np.sign(zp_tar - zp) * max_move_p * CCDPixelCoeff
    else:
        pos_incre = (zp_tar - zp) * CCDPixelCoeff
    move_by(3, pos_incre)

    abs_move_dis += abs(pos_incre)

abs_move_dis = 0.

while abs_move_dis < 1:
    image = get_image()
    image_show()

    para_cv = CVIONS_FAST(image, threshold=0.4)
    xp = para_cv[0, 2]

    if abs(xp_tar - xp) < 1:
        break

    pos_incre = (xp_tar - xp) * CCDPixelCoeff
    move_by(1, pos_incre)

    abs_move_dis += abs(pos_incre)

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
