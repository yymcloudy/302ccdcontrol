import socket
from Sequencer import *
from Data import *
from CVIONS import *


logging.getLogger('Sequencer').disabled = True

client_ccd = socket.socket()
client_ccd.connect(('192.168.32.200', 10030))
client_ccd.settimeout(None)

client_rs240m = socket.socket()
client_rs240m.connect(('192.168.33.3', 10018))
client_rs240m.settimeout(0.5)

MWCarr = data['MWCarr']
MWDetuning = data['MWDetuning']
MWCarrPi = data['MWCarrPi']
# print(MWCarrPi)

MWCarr = MWCarr - 6e-6

print('cmd :SOURce:FREQuency %.6f' % MWCarr)
client_rs240m.send(b':SOURce:FREQuency %.6f\n' % (MWCarr * 1e6))
client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_rs240m.send(b':SOURce:FREQuency?\n')
    recv = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6
    if abs(recv - MWCarr) < 1e-6:
        print('recv :SOURce:FREQuency %.6f' % recv)
        break

for t in np.arange(0.1, 100000, 10000):

    def get_image():
        repeats = 200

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
    np.save("CCDData\\MWRamseyScanTime_%.1f_Detection.npy" % t, image)

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (1,), (50,), (1,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    image = get_image()
    np.save("CCDData\\MWRamseyScanTime_%.1f_Pumping.npy" % t, image)

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW', 'Zero', 'MW', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (1,), (50,), (1,), (MWCarrPi/2,), (t,), (MWCarrPi/2,), (1,), (615,), (2000,), (4438,), (50000,))
    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'ShutterOff', 'MW_ShutterOff', 'SC_EOM147On_ShutterOff', 'MW_ShutterOff', 'ShutterOn', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    # durations = ((1,), (1,), (10000,), (1,), (50,), (1,), (10000,), (MWCarrPi/2,), (t,), (MWCarrPi/2,), (10000,), (1,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    image = get_image()
    np.save("CCDData\\MWRamseyScanTime_%.1f_MWRamsey.npy" % t, image)

    print('%.1f Finish' % t)


client_ccd.send(b'\n')
client_ccd.close()
