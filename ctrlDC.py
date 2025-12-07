import socket
import numpy as np


def get_current_dc():
    client_dc.send(b':SOURce:VOLTage?\n')
    dc = [float(i) for i in client_dc.recv(1024).decode('utf-8').removesuffix('\n').split(',')]
    return dc


def set_dc(dc):
    client_dc.send((':SOURce:VOLTage %s\n' % ','.join(['%d,%.3f' % (i, dc[i]) for i in range(len(dc))])).encode('utf-8'))
    client_dc.recv(1024)


def dc_multiply(dc, p):
    dc = [dc[i] * p for i in range(10)]
    return dc


def set_bias(dcbias, rfbias, edge=None):
    dc = np.zeros(12)
    for i in range(0, 5):
        dc[i] = dc_init[i] + dcbias
    for i in range(5, 10):
        dc[i] = dc_init[i] - dcbias
    for i in range(10, 11):
        dc[i] = dc_init[i] + rfbias
    for i in range(11, 12):
        dc[i] = dc_init[i] - rfbias

    if edge is not None:
        dc[0] += edge
        dc[5] += edge
        dc[4] -= edge
        dc[9] -= edge

    client_dc.send((':SOURce:VOLTage %s\n' % ','.join(['%d,%.3f' % (i, dc[i]) for i in range(12)])).encode('utf-8'))
    client_dc.recv(1024)


client_dc = socket.socket()
client_dc.connect(('192.168.33.3', 10009))
client_dc.settimeout(0.05)

# dc_init = np.array([5.0, 0.4, 0.0, 0.4, 5.0, 5.0, 0.4, 0.0, 0.4, 5.0, 0.5, 0.5])

dc = get_current_dc()
print(dc)
# dc = dc_multiply(dc, 0.9)
# set_dc(dc)

client_dc.send(b'Bye\n')
client_dc.close()
