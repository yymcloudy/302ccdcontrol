import socket
from Sequencer import *
from Data import *
from CVIONS import *


logging.getLogger('Sequencer').disabled = True

client_ccd = socket.socket()
client_ccd.connect(('192.168.32.200', 10030))
client_ccd.settimeout(None)
client_ddsRaman = socket.socket()
client_ddsRaman.connect(('192.168.33.3', 10016))
client_ddsRaman.settimeout(0.5)

client_ddsRaman.send(b':SOURce:3:PROfile:0:FREQuency?\n')
frqi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))
client_ddsRaman.send(b':SOURce:3:PROfile:0:AMPLitude?\n')
ampi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))

print(frqi)
print(ampi)

res = []

for frq in np.arange(239.90, 240.10, 0.005):
    client_ddsRaman.send(b':SOURce:3:PROfile:0:FREQuency %.7f\n' % frq)
    client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ddsRaman.send(b':SOURce:3:PROfile:0:FREQuency?\n')
        recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
        # print(recv)
        if abs(float(recv) - frq) < 1e-7:
            break

    time.sleep(0.1)

    t = 100

    def get_image():
        repeats = 50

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

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (1,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    image = get_image()
    np.save("CCDData\\355RamanScanFrq_%.4f_Detection.npy" % frq, image)

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (1,), (50,), (1,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    image = get_image()
    np.save("CCDData\\355RamanScanFrq_%.4f_Pumping.npy" % frq, image)

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'RamanAG', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (1,), (50,), (1,), (t,), (1,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    image = get_image()
    np.save("CCDData\\355RamanScanFrq_%.4f_FRQ.npy" % frq, image)

    print('%.4f Finish' % frq)


client_ccd.send(b'\n')
client_ccd.close()
