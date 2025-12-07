import socket
import matplotlib.pyplot as plt
from datetime import datetime
import csv
import os

client = socket.socket()
client.connect(('192.168.33.3', 10026))
client.settimeout(0.5)

data = []

figID = 1
plt.figure(figID)
while True:
    if not plt.fignum_exists(figID):
        break

    t0 = datetime.now()
    fname = 'CryoStat Data\\TempCtrl-%s.csv' % t0.strftime('%Y%m%d')

    if not os.path.exists(fname):
        with open(fname, 'w', newline='') as f:
            csv_write = csv.writer(f)
            csv_head = ['Time', 'Temperature(K)']
            csv_write.writerow(csv_head)

    client.send(b':SOURce:TEMPerature?\n')
    recv = client.recv(1024).decode('utf-8').removesuffix('\n')

    with open(fname, 'a+', newline='') as f:
        csv_write = csv.writer(f)
        data_row = [t0.strftime('%Y-%m-%d %H:%M:%S.%f'), recv]
        csv_write.writerow(data_row)

    data.append(float(recv))
    if len(data) > 600:
        data.pop(0)

    plt.clf()
    plt.plot(data, '.b')
    plt.xlabel('Time(s)')
    plt.ylabel('Temperature(K)')
    plt.title('TempCtrl')
    plt.ion()
    plt.pause(1)
    plt.ioff()

client.send(b'\n')
client.close()
