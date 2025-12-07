import socket
import time
from Data import *


def get_pd369_vol():
    client = socket.socket()
    client.settimeout(0.05)
    client.connect(('192.168.33.3', 10020))

    client.send(b':SOURce:AI:%d?\n' % 0)
    vol = float(client.recv(1024).decode('utf-8').removesuffix('\n'))

    client.send(b'Bye\n')
    client.close()

    return vol


def get_dds369(ch):
    client = socket.socket()
    client.connect(('192.168.33.3', 10015))
    client.settimeout(0.5)

    client.send((':SOURce:%d:FREQuency?\n' % ch).encode('utf-8'))
    frq = float(client.recv(1024).decode('utf-8').removesuffix('\n'))

    client.send((':SOURce:%d:AMPLitude?\n' % ch).encode('utf-8'))
    amp = float(client.recv(1024).decode('utf-8').removesuffix('\n'))

    return frq, amp


def set_dds369(ch, frq=None, amp=None):
    client = socket.socket()
    client.connect(('192.168.33.3', 10015))
    client.settimeout(0.5)

    if frq:
        client.send(b':SOURce:%d:FREQuency %.7f\n' % (ch, frq))
        client.recv(1024).decode('utf-8').removesuffix('\n')
        while True:
            client.send(b':SOURce:%d:FREQuency?\n' % ch)
            recv = client.recv(1024).decode('utf-8').removesuffix('\n')
            if abs(float(recv) - frq) < 1e-7:
                break
            time.sleep(0.1)

    if amp:
        client.send(b':SOURce:%d:AMPLitude %.3f\n' % (ch, amp))
        client.recv(1024).decode('utf-8').removesuffix('\n')
        while True:
            client.send(b':SOURce:%d:AMPLitude?\n' % ch)
            recv = client.recv(1024).decode('utf-8').removesuffix('\n')
            if abs(float(recv) - amp) < 1e-4:
                break
            time.sleep(0.1)


ch = 0

AOM369CalibrateFrqAmpFile = data['AOM369CalibrateFrqAmpFunc']
frq = AOM369CalibrateFrqAmpFile[:, 0]
amp = AOM369CalibrateFrqAmpFile[:, 1]

frq_i, amp_i = get_dds369(ch)

res = []
for i in range(len(frq)):
    set_dds369(ch, frq=frq[i], amp=amp[i])
    time.sleep(1)
    vol = get_pd369_vol()
    res.append([frq[i], amp[i], vol])
    print('%.3f' % frq[i], '%.3f' % amp[i], '%.3f' % vol)

set_dds369(ch, frq_i, amp_i)

res = np.array(res)
save({'AOM369CalibrateFrqAmpFile': res})
