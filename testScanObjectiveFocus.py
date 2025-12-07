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


# print('cmd :SOURce:POS:2 %.5f' % (yi - 0.03))
# move_to(2, yi - 0.03)
# print('recv :SOURce:POS:2 %.5f' % (yi - 0.03))
# print('cmd :SOURce:POS:2 %.5f' % (yi - 0.02))
# move_to(2, yi - 0.02)
# print('recv :SOURce:POS:2 %.5f' % (yi - 0.02))
# y_range = np.arange(yi - 0.02, yi + 0.02, 0.002)

# y_range = np.arange(yi, yi + 0.03, 0.002)

# y_range = np.arange(yi, yi + 0.03, 0.03)

# y_num = y_range.shape[0]
# for i in range(y_num):
#     move_to(2, y_range[i])
#     image = get_image()
#     np.save("CCDData\\ScanObjectiveFocus_%d_y=%f.npy" % (i, y_range[i]), image)

pos = np.round(np.load("CCDData\\DefaultPos.npy"))


def fun_1():
    image = get_image()[:, 200: 400]
    pks = peak_local_max(image, min_distance=3, threshold_rel=0.2)
    p_mean = np.mean([image[pos[0], pos[1]] for pos in pks])
    # print(np.mean(pos[:, 1]))
    print(np.mean(pks[:, 0]), p_mean)
    plt.figure()
    plt.imshow(image)
    axes = plt.gca()
    for i in range(pks.shape[0]):
        circle = plt.Circle((0 + pks[i, 1], pks[i, 0]), 1, color='r', fill=False)
        # circle = plt.Circle((0 + pos[i, 0], pos[i, 1]), 1, color='r', fill=False)
        axes.add_artist(circle)
    plt.show()


success = False


def fun_2():
    move_to(2, yi - 0.03)
    move_to(2, yi - 0.02)
    y_range = np.arange(yi - 0.02, yi + 0.02, 0.002)
    y_num = y_range.shape[0]
    res = []
    for i in range(y_num):
        move_to(2, y_range[i])
        image = get_image()[:, 200: 400]
        pks = peak_local_max(image, min_distance=3, threshold_rel=0.2)
        p_mean = np.mean([image[pos[0], pos[1]] for pos in pks])
        res.append([y_range[i], p_mean])
        # plt.figure()
        # plt.imshow(image)
        # axes = plt.gca()
        # for i in range(pks.shape[0]):
        #     circle = plt.Circle((0 + pks[i, 1], pks[i, 0]), 1, color='r', fill=False)
        #     axes.add_artist(circle)
        # plt.title(p_mean)
        # plt.show()
    res = np.array(res)
    p_mean_list = res[:, 1]
    p_mean_sort_index = np.argsort(p_mean_list)
    p_mean_max = p_mean_list[p_mean_sort_index[-1]]
    p_mean_second_max = p_mean_list[p_mean_sort_index[-2]]
    p_mean_third_max = p_mean_list[p_mean_sort_index[-3]]
    p_mean_min = p_mean_list[p_mean_sort_index[0]]
    # print(p_mean_max, p_mean_second_max, p_mean_third_max, p_mean_min + (p_mean_max - p_mean_min) * 0.95)

    move_to(2, yi - 0.03)
    move_to(2, yi - 0.02)
    y_range = np.arange(yi - 0.02, yi + 0.02, 0.002)
    y_num = y_range.shape[0]
    for i in range(y_num):
        move_to(2, y_range[i])
        image = get_image()[:, 200: 400]
        pks = peak_local_max(image, min_distance=3, threshold_rel=0.2)
        p_mean = np.mean([image[pos[0], pos[1]] for pos in pks])
        if p_mean > np.min([p_mean_second_max, p_mean_max * 0.95 + p_mean_min * 0.05]):
            success = True
            print('success', p_mean)
            break

    plt.figure()
    plt.plot(res[:, 0], res[:, 1])
    plt.show()


def fun_3():
    # figID = 1
    # plt.figure(figID, figsize=(20, 2))

    xp_tar = 30

    CCDPixelCoeff = data['CCDPixelCoeff']

    abs_move_dis = 0.

    while abs_move_dis < 0.05:
        image = get_image()[:, 200: 400]
        # image_show(image)
        pks = peak_local_max(image, min_distance=3, threshold_rel=0.2)
        xp = np.mean(pks[:, 0])

        print(xp)
        if abs(xp_tar - xp) < 1:
            break

        pos_incre = (xp_tar - xp) * CCDPixelCoeff
        move_by(1, pos_incre)

        abs_move_dis += abs(pos_incre)

    print('Final Move', abs_move_dis)


fun_2()
fun_1()
fun_3()

# move_to(2, yi - 0.03)
# move_to(2, yi - 0.02)
# move_to(2, yi)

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
