import socket
import matplotlib.pyplot as plt
from Sequencer import *
from Data import *
from CVIONS import *


def get_image(repeats=50):
    client_ccd.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:NUM?\n')
        recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
        if int(float(recv)) == repeats:
            break

    client_ccd.send(b':MEASure:KINEtics:RUN ON\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            break

    while True:
        client_ccd.send(b':MEASure:KINEtics:READy?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == '1':
            break

    SequencerQuery(durations, states, repeats)

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

        time.sleep(0.1)

    client_ccd.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
    num = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
    width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
    height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
    recv = ''

    while True:
        recv += client_ccd.recv(1000000).decode('utf-8')
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width).astype(
        np.float64)
    for i in range(image.shape[0]):
        image[i, :, :] -= background(image[i, :, :])

    return image


def get_count(data1):
    N = para_cv.shape[0]
    # N = 20
    d = 3

    c1 = np.zeros(N)
    for i in range(N):
        x = round(para_cv[i, 1])
        y = round(para_cv[i, 2])
        c1[i] = np.mean(data1[y - d:y + d + 1, x - d:x + d + 1])

    return c1


logging.getLogger('Sequencer').disabled = True

client_ccd = socket.socket()
client_ccd.connect(('192.168.33.2', 10030))
client_ccd.settimeout(None)

client_dds369 = socket.socket()
client_dds369.connect(('192.168.33.3', 10015))
client_dds369.settimeout(0.5)

_, body = ImportSequenceFile('Sequence\\CCDDetection.seq')
durations, states, _ = CompileSequence(body)

client_dds369.send(b':SOURce:2:FREQuency?\n')
frqi = float(client_dds369.recv(1024).decode('utf-8').removesuffix('\n'))

image = get_image(repeats=50)
data1 = np.mean(image, 0)
para_cv = CVIONS_FAST(data1, 1.5, 0.5)

_, axes = plt.subplots()
for i in range(para_cv.shape[0]):
# for i in range(20):
    circle = plt.Circle((para_cv[i, 1], para_cv[i, 2]), np.sqrt(para_cv[i, 3] / np.pi), color='r', fill=False)
    axes.add_artist(circle)
plt.title('Detection, %d Ions' % para_cv.shape[0])
plt.imshow(data1)
plt.axis('off')
plt.show()

res = []

for frq in range(110, 151, 2):
    client_dds369.send(b':SOURce:2:FREQuency %.7f\n' % frq)
    client_dds369.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_dds369.send(b':SOURce:2:FREQuency?\n')
        recv = client_dds369.recv(1024).decode('utf-8').removesuffix('\n')
        if abs(float(recv) - frq) < 1e-7:
            break

    time.sleep(0.1)

    image = get_image()
    data1 = np.mean(image, 0)

    count = float(np.mean(get_count(data1)))
    res.append([frq, count])
    print('%.3f %.2f' % (frq, count))

print('cmd :SOURce:2:FREQuency %.7f' % frqi)
client_dds369.send(b':SOURce:2:FREQuency %.7f\n' % frqi)
client_dds369.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_dds369.send(b':SOURce:2:FREQuency?\n')
    recv = float(client_dds369.recv(1024).decode('utf-8').removesuffix('\n'))
    if abs(recv - frqi) < 1e-7:
        print('recv :SOURce:2:FREQuency %.7f' % recv)
        break

client_ccd.send(b'\n')
client_ccd.close()

res = np.array(res)
save({'DetectionFrquencyCCDFile': res})

x = res[:, 0]
y = res[:, 1]
plt.plot(x, y, '.b')
plt.xlabel('Frequency(MHz)')
plt.ylabel('Count MEAN')
plt.title('Detection Scan Frequency')
plt.show()
