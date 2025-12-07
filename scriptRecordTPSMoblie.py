import matplotlib.pyplot as plt
from datetime import datetime
import csv
import os
import serial
import time


ser = serial.Serial(port='COM8', baudrate=9600, timeout=0.5)  # open serial

data = []

figID = 1
plt.figure(figID)
while True:
    if not plt.fignum_exists(figID):
        break

    t0 = datetime.now()
    fname = 'CryoStat Data\\TPSMobile-%s.csv' % t0.strftime('%Y%m%d')

    if not os.path.exists(fname):
        with open(fname, 'w', newline='') as f:
            csv_write = csv.writer(f)
            csv_head = ['Time', 'Pressure(mBar)']
            csv_write.writerow(csv_head)

    ser.write(b'\x02\x80\x32\x32\x34\x30\x03\x38\x37')  # read pressure command
    time.sleep(0.1)  # wait for device response
    recv = ser.read(256)[6:13].decode('utf-8')  # data interpreter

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
    plt.ylabel('Pressure(mBar)')
    plt.title('TPSMobile')
    plt.ion()
    plt.pause(1)
    plt.ioff()

ser.close()  # close serial
