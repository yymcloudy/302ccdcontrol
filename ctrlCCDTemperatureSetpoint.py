import socket
import time

client = socket.socket()
client.connect(('192.168.33.2', 10030))
client.settimeout(0.5)

# Single Scan Loop
# t = -68
# Kinetics
t = -72

print('cmd :SOURce:TEMPerature:SETPoint %f' % t)

client.send((':SOURce:TEMPerature:SETPoint %f\n' % t).encode('utf-8'))
client.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client.send(b':SOURce:TEMPerature:SETPoint?\n')
    recv = client.recv(1024).decode('utf-8').removesuffix('\n')
    if abs(float(recv) - t) < 1e-3:
        print('recv :SOURce:TEMPerature:SETPoint %s' % recv)
        break
    time.sleep(0.05)

client.send(b'\n')
client.close()
