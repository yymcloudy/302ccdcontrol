import socket
import time
import matplotlib.pyplot as plt
from datetime import datetime
import csv
import os
from CVIONS import *


def plot_image(image):
    plt.clf()
    plt.imshow(image, cmap='gray')
    plt.title('%d' % np.max(image))
    plt.tight_layout()
    plt.axis('off')
    try:
        para_cv = CVIONS_FAST(image[:, :], threshold=0.45)
        axes = plt.gca()
        circle = plt.Circle((0 + para_cv[0, 1], para_cv[0, 2]), np.sqrt(para_cv[0, 3] / np.pi), color='r', fill=False)
        axes.add_artist(circle)
        plt.title('x: %.1f, y: %.1f' % (para_cv[0, 1], para_cv[0, 2]))

        t0 = datetime.now()
        fname = 'IonPosition\\%s.csv' % t0.strftime('%Y%m%d')

        if not os.path.exists(fname):
            with open(fname, 'w', newline='') as f:
                csv_write = csv.writer(f)
                csv_head = ['Time', 'X', 'Y']
                csv_write.writerow(csv_head)

        with open(fname, 'a+', newline='') as f:
            csv_write = csv.writer(f)
            data_row = [t0.strftime('%Y-%m-%d %H:%M:%S.%f'), para_cv[0, 1], para_cv[0, 2]]
            csv_write.writerow(data_row)

    except:
        pass

    plt.ion()
    plt.pause(0.1)
    plt.ioff()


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

figID = 1
plt.figure(figID, figsize=(20, 2))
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

    plot_image(image)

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
