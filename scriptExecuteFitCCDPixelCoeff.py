import socket
import time
import matplotlib.pyplot as plt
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


client_ccd = socket.socket()
client_ccd.connect(('192.168.33.2', 10030))
client_ccd.settimeout(0.5)

client_esp = socket.socket()
client_esp.connect(('192.168.33.6', 10022))
client_esp.settimeout(0.5)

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

client_ccd.send(b':SOURce:IMAGe:SINGlescan:WIDTH?\n')
width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))
client_ccd.send(b':SOURce:IMAGe:SINGlescan:HEIGHT?\n')
height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

figID = 1
plt.figure(figID, figsize=(20, 2))

init_success = False

for z in np.arange(z0, z0+1, 0.03):
    image = get_image()
    image_show()

    para_cv = CVIONS_FAST(image, threshold=0.4)
    zp = para_cv[0, 1]

    if zp < 250:
        init_success = True
        break
    else:
        move_to(3, z)

if init_success:
    print('cmd :SOURce:POS:3?')
    client_esp.send(b':SOURce:POS:3?\n')
    z1 = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))
    print('recv :SOURce:POS:3 %.5f' % z1)

    for z in np.arange(z1, z1-0.3, -0.01):
        image = get_image()
        image_show()

        para_cv = CVIONS_FAST(image, threshold=0.4)
        zp = para_cv[0, 1]

        if zp > 300:
            break
        else:
            move_to(3, z)

    print('cmd :SOURce:POS:3?')
    client_esp.send(b':SOURce:POS:3?\n')
    z2 = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))
    print('recv :SOURce:POS:3 %.5f' % z2)

    coeff_data = []

    for z in np.arange(z2-0.01, z2-1, -0.01):
        image = get_image()
        image_show()

        para_cv = CVIONS_FAST(image, threshold=0.4)
        zp = para_cv[0, 1]

        coeff_data.append([zp, z])

        if zp > 700:
            break
        else:
            move_to(3, z)

    coeff_data = np.array(coeff_data)
    save({'CCDPixelCoeffFile': coeff_data})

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
