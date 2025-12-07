import socket
import matplotlib.pyplot as plt
from Sequencer import *
from Data import *

logging.getLogger('Sequencer').disabled = True

client = socket.socket()
client.connect(('192.168.33.2', 10030))
client.settimeout(None)

# for zero_time in np.arange(0.1, 50000.1+1e-6, 10000):
# for zero_time in np.arange(60000.1, 100000.1+1e-6, 10000):
for zero_time in np.arange(20000.1, 20000.1+1e-6, 10000):
    # zero_time = 300000
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (zero_time,), (1161,), (2000,), (10000,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    repeats = 200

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
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

    np.save("CCDData\\Detection.npy", image)
    np.save("CCDData\\DetectionScanDelay_%.1f_%s.npy" % (zero_time, tnow()), image)

    # plt.figure(figsize=(20, 2))
    # plt.imshow(np.mean(image, 0))
    # plt.tight_layout()
    # plt.axis('off')
    # plt.show()

client.send(b'\n')
client.close()
