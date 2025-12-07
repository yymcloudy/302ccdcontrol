import socket
from Sequencer import *
from Data import *
from CVIONS import *


def ctrl_356(stat):
    client_rp1 = socket.socket()
    client_rp1.connect(('192.168.33.3', 10020))
    client_rp1.settimeout(0.5)

    dev = 3

    client_rp1.send(b':SOURce:DO:%d %d\n' % (dev, stat))
    client_rp1.recv(1024).decode('utf-8').removesuffix('\n')
    while True:
        client_rp1.send(b':SOURce:DO:%d?\n' % dev)
        res = int(client_rp1.recv(1024).decode('utf-8').removesuffix('\n'))
        if res == stat:
            break
    time.sleep(0.1)

    client_rp1.send(b'\n')
    client_rp1.close()


def threshold_method(data1, enp=True):  # exclude noise pixel
    para_cv = data['PARA_CV']
    d = 3
    thr = 61
    x = round(para_cv[0, 1])
    y = round(para_cv[0, 2])
    if enp:
        c1 = np.array([0.] * data1.shape[0])
        cm1 = np.array([data1[i, y - d:y + d + 1, x - d:x + d + 1].ravel() for i in range(data1.shape[0])])
        for j in range(cm1.shape[0]):
            ord1 = np.argsort(cm1[j, :])
            s1 = []
            for k in range(-5, -1):
                s1.append(cm1[j, ord1[k]])
            c1[j] = np.mean(s1)
    else:
        c1 = np.mean(np.mean(data1[:, y-d:y+d+1, x-d:x+d+1], 2), 1)
    res1 = np.count_nonzero(c1 > thr) / len(c1)
    return res1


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

MWCarrPi = 43.2

# MWCarr = MWCarr - 6e-6

print('cmd :SOURce:FREQuency %.6f' % MWCarr)
client_rs240m.send(b':SOURce:FREQuency %.6f\n' % (MWCarr * 1e6))
client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_rs240m.send(b':SOURce:FREQuency?\n')
    recv = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6
    if abs(recv - MWCarr) < 1e-6:
        print('recv :SOURce:FREQuency %.6f' % recv)
        break

# for t in np.arange(0.1, 1000000+1, 100000):
for t in np.arange(400000.1, 1000000+1, 1000000):
# for t in np.arange(0.1, 200000.2, 100000):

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
    durations = ((1,), (1,), (1000,), (1,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    image = get_image()
    np.save("CCDData\\MWEchoScanTime_%.1f_Detection.npy" % t, image)
    print('Detection Finish')

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (1000,), (1,), (50,), (1,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    image = get_image()
    np.save("CCDData\\MWEchoScanTime_%.1f_Pumping.npy" % t, image)
    print('Pumping Finish')

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'ShutterOff', 'MW1_ShutterOff', 'MW3_ShutterOff', 'MW2_ShutterOff', 'SC_EOM147On_ShutterOff', 'MW1_ShutterOff', 'MW3_ShutterOff', 'MW2_ShutterOff', 'ShutterOff', 'MW1_ShutterOff', 'MW3_ShutterOff', 'MW2_ShutterOff', 'SC_EOM147On_ShutterOff', 'MW1_ShutterOff', 'MW3_ShutterOff', 'MW2_ShutterOff', 'ShutterOff', 'MW1_ShutterOff', 'MW3_ShutterOff', 'MW2_ShutterOff', 'ShutterOff', 'MW1_ShutterOff', 'MW3_ShutterOff', 'MW2_ShutterOff', 'ShutterOn', 'CCD', 'Detection', 'Zero', 'Cooling')
    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'ShutterOff', 'MW_ShutterOff', 'ShutterOff', 'MW_ShutterOff', 'ShutterOff', 'MW_ShutterOff', 'ShutterOn', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (1000,), (1,), (50,), (10000,), (MWCarrPi / 2,), (MWCarrPi * 2,), (MWCarrPi * 2,), (t,), (MWCarrPi / 2,), (MWCarrPi * 2,), (MWCarrPi * 2,), (1,), (MWCarrPi / 2,), (MWCarrPi * 2,), (MWCarrPi * 2,), (t,), (MWCarrPi / 2,), (MWCarrPi * 2,), (MWCarrPi * 2,), (1,), (MWCarrPi / 2,), (MWCarrPi * 2,), (MWCarrPi * 2,), (1,), (MWCarrPi / 2,), (MWCarrPi * 2,), (MWCarrPi * 2,), (10000,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    image = get_image()
    np.save("CCDData\\MWEchoScanTime_%.1f_MWEcho.npy" % t, image)
    print('MWEcho Finish')

    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'ShutterOff', 'MW1_ShutterOff', 'MW3_ShutterOff', 'MW2_ShutterOff', 'SC_EOM147On_ShutterOff', 'MW1_ShutterOff', 'MW3_ShutterOff', 'MW2_ShutterOff', 'ShutterOff', 'MW1_ShutterOff', 'MW3_ShutterOff', 'MW2_ShutterOff', 'SC_EOM147On_ShutterOff', 'MW1_ShutterOff', 'MW3_ShutterOff', 'MW2_ShutterOff', 'ShutterOn', 'CCD', 'Detection', 'Zero', 'Cooling')
    # # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'ShutterOff', 'MW_ShutterOff', 'ShutterOff', 'MW_ShutterOff', 'ShutterOff', 'MW_ShutterOff', 'ShutterOn', 'CCD', 'Detection', 'Zero', 'Cooling')
    # durations = ((1,), (1,), (1000,), (1,), (50,), (10000,), (MWCarrPi / 2,), (MWCarrPi * 2,), (MWCarrPi * 2,), (t,), (MWCarrPi / 2,), (MWCarrPi * 2,), (MWCarrPi * 2,), (1,), (MWCarrPi / 2,), (MWCarrPi * 2,), (MWCarrPi * 2,), (t,), (MWCarrPi / 2,), (MWCarrPi * 2,), (MWCarrPi * 2,), (10000,), (615,), (2000,), (4438,), (50000,))
    # body = ExportSequenceBody(chapterNames, durations)
    # durations, states, _ = CompileSequence(body)
    # image = get_image()
    # np.save("CCDData\\MWEchoScanTime_%.1f_MWEchoEnd0.npy" % t, image)

    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'ShutterOff', 'MW_ShutterOff', 'SC_EOM147On_ShutterOff', 'MW_ShutterOff', 'SC_EOM147On_ShutterOff', 'MW_ShutterOff', 'ShutterOn', 'CCD', 'Detection', 'Zero', 'Cooling')
    # # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'ShutterOff', 'MW_ShutterOff', 'ShutterOff', 'MW_ShutterOff', 'ShutterOff', 'MW_ShutterOff', 'ShutterOn', 'CCD', 'Detection', 'Zero', 'Cooling')
    # durations = ((1,), (1,), (1000,), (1,), (50,), (10000,), (MWCarrPi/2,), (t,), (MWCarrPi,), (t,), (MWCarrPi/2,), (10000,), (615,), (2000,), (4438,), (50000,))
    # body = ExportSequenceBody(chapterNames, durations)
    # durations, states, _ = CompileSequence(body)
    # image = get_image()
    # np.save("CCDData\\MWEchoScanTime_%.1f_MWEchoEnd0.npy" % t, image)

    print('%.1f Finish' % t)

client_ccd.send(b'\n')
client_ccd.close()
