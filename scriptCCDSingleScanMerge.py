import socket
import time
import numpy as np
import matplotlib.pyplot as plt
from Sequencer import *
from CVIONS import *
from Data import *


def ctrl_ccd_single_scan(stat):
    if stat == 'ON':
        client_ccd.send(b':STATus:LOOP:SINGlescan ON\n')
        client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

        while True:
            client_ccd.send(b':STATus:LOOP:SINGlescan?\n')
            if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
                break
            time.sleep(0.05)

        t0 = datetime.now()
        while True:
            client_ccd.send(b':SOURce:IMAGe:SINGlescan:TIME?\n')
            recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
            if datetime.strptime(recv, '%Y-%m-%d %H:%M:%S.%f') > t0:
                break

    elif stat == 'OFF':
        client_ccd.send(b':STATus:LOOP:SINGlescan OFF\n')
        client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

        while True:
            client_ccd.send(b':STATus:LOOP:SINGlescan?\n')
            if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
                break


def get_ccd_single_scan_data_shape():
    client_ccd.send(b':SOURce:IMAGe:SINGlescan:WIDTH?\n')
    width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))
    client_ccd.send(b':SOURce:IMAGe:SINGlescan:HEIGHT?\n')
    height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    return height, width


def get_ccd_single_scan_image(repeats=50):
    data = np.zeros((repeats, height, width))
    for i in range(repeats):
        client_ccd.send(b':SOURce:IMAGe:SINGlescan:DATA?\n')
        recv = ''
        while True:
            recv += client_ccd.recv(100000).decode('utf-8')
            if recv.endswith('\n'):
                break
            time.sleep(0.01)
        image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(height, width)
        data[i, :, :] = image

    return np.mean(data, 0)


def ctrl_esp_move_to(axis, pos):
    client_esp.send(b':SOURce:POS:%d %.5f\n' % (axis, pos))
    client_esp.recv(1024).decode('utf-8').removesuffix('\n')
    while True:
        client_esp.send(b':SOURce:POS:%d?\n' % axis)
        pos_now = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))
        if abs(pos_now - pos) < 1e-5:
            break
    time.sleep(0.1)


def get_esp_pos(axis):
    client_esp.send(b':SOURce:POS:%d?\n' % axis)
    pos = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))

    return pos


client_ccd = socket.socket()
client_ccd.connect(('192.168.33.2', 10030))
client_ccd.settimeout(0.5)

client_esp = socket.socket()
client_esp.connect(('192.168.33.6', 10022))
client_esp.settimeout(0.5)

ctrl_ccd_single_scan('ON')
height, width = get_ccd_single_scan_data_shape()

z1 = 5.85-0.3
z2 = 5.85+0.3
z_step = 0.05

z_range = np.arange(z1, z2 + z_step * 0.01, z_step)
data = np.zeros((len(z_range), height, width))

pos_init = get_esp_pos(3)

ctrl_esp_move_to(3, z1 - z_step * 2)
time.sleep(1)
ctrl_esp_move_to(3, z1)
time.sleep(1)
print('Single Scan Merge:')
for i in range(len(z_range)):
    print('%d of %d' % (i + 1, len(z_range)))
    ctrl_esp_move_to(3, z_range[i])
    time.sleep(1)
    data[i, :, :] = get_ccd_single_scan_image(repeats=100)
ctrl_esp_move_to(3, pos_init)

ctrl_ccd_single_scan('OFF')

client_ccd.send(b'\n')
client_ccd.close()

client_esp.send(b'\n')
client_esp.close()

np.save("CCDData\\SingleScanMerge.npy", {'ZRange': z_range, 'Data': data})
np.save("CCDData\\SingleScanMerge_%s.npy" % tnow(), {'ZRange': z_range, 'Data': data})
