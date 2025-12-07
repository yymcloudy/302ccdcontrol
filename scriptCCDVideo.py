from datetime import datetime
import socket
import time
import matplotlib.pyplot as plt
from CVIONS import *
from Data import tnow


def plot_image(image):
    plt.clf()
    plt.imshow(image, cmap='gray')
    plt.title('%d' % np.max(image))
    plt.tight_layout()
    plt.axis('off')

    if CVIONS_TRIGGER:
        try:
            para_cv = CVIONS_FAST(image[:, :], threshold=0.45)
            # k, b = np.polyfit(para_cv[:, 1], para_cv[:, 2], 1)
            # plt.plot(np.arange(1000), np.arange(1000) * k + b)
            # plt.title(k)
            axes = plt.gca()
            for i in range(para_cv.shape[0]):
                circle = plt.Circle((0 + para_cv[i, 1], para_cv[i, 2]), np.sqrt(para_cv[i, 3] / np.pi), color='r',
                                    fill=False)
                axes.add_artist(circle)
            plt.title('%d ions, len %d pxs' % (para_cv.shape[0], round(para_cv[-1, 1] - para_cv[0, 1])))

        except:
            pass

    plt.ion()
    plt.pause(0.1)
    plt.ioff()


def plot_image_1d(image):
    para_cv = CVIONS_FAST(image, threshold=0.3)
    plt.title('%d ions, len %d pxs' % (para_cv.shape[0], round(para_cv[-1, 1] - para_cv[0, 1])))

    plt.clf()
    plt.bar(range(para_cv.shape[0]), para_cv[:, 0])
    plt.title('%d' % np.max(image))
    plt.ion()
    plt.pause(0.1)
    plt.ioff()


CVIONS_TRIGGER = False
# CVIONS_TRIGGER = True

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

t0 = datetime.now()
while True:
    client.send(b':SOURce:IMAGe:SINGlescan:TIME?\n')
    recv = client.recv(1024).decode('utf-8').removesuffix('\n')
    if datetime.strptime(recv, '%Y-%m-%d %H:%M:%S.%f') > t0:
        break

client.send(b':SOURce:IMAGe:SINGlescan:WIDTH?\n')
width = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
client.send(b':SOURce:IMAGe:SINGlescan:HEIGHT?\n')
height = int(client.recv(1024).decode('utf-8').removesuffix('\n'))

figID = 1
plt.figure(figID, figsize=(20, 20))
while True:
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
    print(tnow(), np.mean(image))
    plot_image(image)
    # plot_image_1d(image)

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
