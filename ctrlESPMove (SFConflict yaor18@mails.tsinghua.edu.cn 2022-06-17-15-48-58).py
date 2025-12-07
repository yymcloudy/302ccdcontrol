import socket
import time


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


def get_esp_pos(axis):
    client_esp.send(b':SOURce:POS:%d?\n' % axis)
    pos = float(client_esp.recv(1024).decode('utf-8').removesuffix('\n'))

    return pos


def axial_scan():
    move_by(3, -0.2)
    time.sleep(1)
    move_by(3, 0.4)
    time.sleep(1)
    move_by(3, -0.2)


client_esp = socket.socket()
client_esp.connect(('192.168.33.6', 10022))
client_esp.settimeout(0.5)

# move_by(1, -0.005)
# move_to(1, 4.735)

move_by(2, 0.002)
# move_by(2, -0.01)
# move_by(2, 0.01)

# axial_scan()
# move_by(3, 0.1)
# move_to(3, 6.1)
# move_to(3, 6.9)
# move_to(3, 7.1)

# 20220106
# move_to(1, 4.74)
# move_to(2, 11.11)
# move_to(3, 6.885)

# 20220414
# move_to(1, 4.734)
# move_to(2, 11.118)
# move_to(3, 6.9)

# 20220416
# move_to(1, 3.748)
# move_to(2, 11.138)
# move_to(3, 6.163)

print(get_esp_pos(3))

client_esp.send(b'\n')
client_esp.close()
