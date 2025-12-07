import socket
import time
import matplotlib.pyplot as plt
import numpy as np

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
    time.sleep(1)


def gauss_1d_fit():
    vbin = 5

    x0 = round(para_cv[0, 1])
    y0 = round(para_cv[0, 2])

    image_mean = np.mean(image[y0-vbin:y0+vbin+1, x0-40:x0+41], 0)

    x = np.arange(image_mean.shape[0])
    y = image_mean

    amp_t = np.max(y)
    x0_t = np.argmax(y)
    sgm_t = FWHM(x, y) / (2 * np.sqrt(2 * np.log(2)))
    bg_t = np.min(y)
    p0_t = [amp_t, x0_t, sgm_t, bg_t]

    p0, _ = curve_fit(gaussian, x, y, p0_t)
    [amp, x0, sgm, bg] = p0

    # print(p0)
    x_plot = np.linspace(0, image_mean.shape[0], 1000)
    y_plot = gaussian(x_plot, *p0)
    plt.plot(x, y, '.b')
    plt.plot(x_plot, y_plot, 'r')
    plt.title('AMP=%.1f,  SGM=%.1f,  BG=%.1f' % (amp, sgm, bg))
    plt.ion()
    plt.pause(0.1)
    plt.ioff()

    return sgm
    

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

plt.figure(1, figsize=(20, 2))
plt.figure(2, figsize=(20, 10))

print('cmd :SOURce:POS:2 %.5f' % (yi - 0.03))
move_to(2, yi - 0.03)
print('recv :SOURce:POS:2 %.5f' % (yi - 0.03))

print('cmd :SOURce:POS:2 %.5f' % (yi - 0.015))
move_to(2, yi - 0.015)
print('recv :SOURce:POS:2 %.5f' % (yi - 0.015))

try:
    y_range = np.arange(yi - 0.015, yi + 0.01, 0.002)
    y_num = y_range.shape[0]
    M1 = int(np.sqrt(y_num))
    M2 = int(np.ceil(y_num / M1))
    for i in range(y_num):
        move_to(2, y_range[i])

        image = get_image()
        plt.figure(1)
        image_show()
        para_cv = CVIONS_FAST(image, threshold=0.7)

        plt.figure(2)
        plt.subplot(M1, M2, i + 1)
        sgm_now = abs(gauss_1d_fit())

        if sgm_now <= 1.8:
            break

except Exception as e:
    print(e)
    print('cmd :SOURce:POS:2 %.5f' % yi)
    move_to(2, yi)
    print('recv :SOURce:POS:2 %.5f' % yi)

# print('cmd :SOURce:POS:2 %.5f' % yi)
# move_to(2, yi)
# print('recv :SOURce:POS:2 %.5f' % yi)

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

plt.figure(1)
plt.close()
plt.figure(2)
plt.show()
