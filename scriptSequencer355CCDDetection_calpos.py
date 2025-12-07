import socket
import matplotlib.pyplot as plt
import numpy as np
from CVIONS import *
from Sequencer import *
from Data import *

logging.getLogger('Sequencer').disabled = True

client = socket.socket()
client.connect(('192.168.33.2', 10030))
client.settimeout(None)

_, body = ImportSequenceFile('Sequence\\CCDDetection.seq')
durations, states, _ = CompileSequence(body)

repeats = 100

print('cmd :MEASure:KINEtics:NUM %d' % repeats)
client.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
client.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client.send(b':MEASure:KINEtics:NUM?\n')
    recv = client.recv(1024).decode('utf-8').removesuffix('\n')
    if int(float(recv)) == repeats:
        print('recv :MEASure:KINEtics:NUM %d' % repeats)
        break

print('cmd :MEASure:KINEtics:RUN ON')
client.send(b':MEASure:KINEtics:RUN ON\n')
client.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client.send(b':MEASure:KINEtics:RUN?\n')
    if client.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
        print('recv :MEASure:KINEtics:RUN ON')
        break

while True:
    client.send(b':MEASure:KINEtics:READy?\n')
    if client.recv(1024).decode('utf-8').removesuffix('\n') == '1':
        print('recv :MEASure:KINEtics:READy 1')
        break

SequencerQuery(durations, states, repeats)

while True:
    client.send(b':MEASure:KINEtics:RUN?\n')
    if client.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
        break

    time.sleep(0.1)

client.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
num = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
print('recv :SOURce:IMAGe:KINEtics:NUM %d' % num)

client.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
width = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
print('recv :SOURce:IMAGe:KINEtics:WIDTH %d' % width)

client.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
height = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
print('recv :SOURce:IMAGe:KINEtics:HEIGHT %d' % height)

client.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
recv = ''

while True:
    recv += client.recv(1000000).decode('utf-8')
# recv 是900*60的一个字符串格式，并且每个数字有，隔开
    if recv.endswith('\n'):
        break

    time.sleep(0.01)

image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)
# print(image.shape)
#image.shape (repeat, height, width)

# np.save("CCDData\\Detection.npy", image)
np.save("CCDData\\Detection_%s.npy" % tnow(), image)

image_mean = np.mean(image, 0)
plt.clf()
plt.imshow(image_mean, cmap='gray')
plt.title('%d' % np.max(image_mean))
plt.tight_layout()
plt.axis('off')
para_cv = CVIONS_FAST(image_mean[:, :], threshold= 0.45)
# k, b = np.polyfit(para_cv[:, 1], para_cv[:, 2], 1)
# plt.plot(np.arange(1000), np.arange(1000) * k + b)
# plt.title(k)
axes = plt.gca()
for i in range(para_cv.shape[0]):
    circle = plt.Circle((0 + para_cv[i, 1], para_cv[i, 2]), np.sqrt(para_cv[i, 3] / np.pi), color='r',
                        fill=False)
    axes.add_artist(circle)
plt.title('%d ions, len %d pxs' % (para_cv.shape[0], round(para_cv[-1, 1] - para_cv[0, 1])))
# plt.figure(figsize=(20, 2))
# plt.imshow(image_mean)
# plt.tight_layout()
# plt.axis('off')
# plt.show()
plt.ion()
plt.pause(10)
plt.ioff()

client.send(b'\n')
client.close()
