import socket
import matplotlib.pyplot as plt

client = socket.socket()
client.connect(('192.168.33.2', 10030))
client.settimeout(0.5)

data = []

figID = 1
plt.figure(figID)
while True:
    if not plt.fignum_exists(figID):
        break

    client.send(b':STATus:TEMPerature:VALUe?\n')
    data.append(float(client.recv(1024).decode('utf-8').removesuffix('\n')))
    if len(data) > 600:
        data.pop(0)

    client.send(b':STATus:TEMPerature:STABilized?\n')
    stb = client.recv(1024).decode('utf-8').removesuffix('\n')

    plt.clf()
    plt.plot(data, '.b')
    plt.xlabel('Time(s)')
    plt.ylabel('Temperature(C)')
    plt.title('STABLIZED' if stb == '1' else '')
    plt.ion()
    plt.pause(1)
    plt.ioff()


client.send(b'\n')
client.close()
