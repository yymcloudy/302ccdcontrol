import matplotlib.pyplot as plt
from Sequencer import *
import numpy as np
from CVIONS import *
from Data import *
import socket

logging.getLogger('Sequencer').disabled = True

client_ccd = socket.socket()
client_ccd.connect(('192.168.32.200', 10030))
client_ccd.settimeout(None)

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

def remove_bg(data):
    for j in range(data.shape[0]):
        data[j, :, :] -= background(data[j, :, :])


def threshold_method(enp=True):  # exclude noise pixel
    thr_in_d = [0] * 5
    fid_in_d = [0] * 5
    for d in range(1, 6):
        x = round(para_cv[ion_no, 1])
        y = round(para_cv[ion_no, 2])

        if enp:
            c1 = np.array([0.] * data1.shape[0])
            c0 = np.array([0.] * data0.shape[0])
            cm1 = np.array([data1[i, y - d:y + d + 1, x - d:x + d + 1].ravel() for i in range(data1.shape[0])])
            cm0 = np.array([data0[i, y - d:y + d + 1, x - d:x + d + 1].ravel() for i in range(data0.shape[0])])
            for j in range(cm1.shape[0]):
                ord1 = np.argsort(cm1[j, :])
                ord0 = np.argsort(cm0[j, :])
                s1 = []
                s0 = []
                for k in range(-5, -1):
                    s1.append(cm1[j, ord1[k]])
                    s0.append(cm0[j, ord0[k]])
                c1[j] = np.mean(s1)
                c0[j] = np.mean(s0)
        else:
            c1 = np.mean(np.mean(data1[:, y-d:y+d+1, x-d:x+d+1], 2), 1)
            c0 = np.mean(np.mean(data0[:, y-d:y+d+1, x-d:x+d+1], 2), 1)

        thr = [j for j in range(1, 100, 1)]
        res0 = [0.] * len(thr)
        res1 = [0.] * len(thr)
        res2 = [0.] * len(thr)
        for j in range(len(thr)):
            res0[j] = np.count_nonzero(c0 > thr[j]) / len(c0)
            res1[j] = np.count_nonzero(c1 < thr[j]) / len(c1)
            res2[j] = np.max([res0[j], res1[j]])

        fid = np.min(res2)
        thr_list = thr[np.argmin(res2)]

        thr_in_d[d-1] = thr_list
        fid_in_d[d-1] = fid

    err_min = fid_in_d[np.argmin(fid_in_d)]
    d_best = np.argmin(fid_in_d) + 1
    thr_best = thr_in_d[np.argmin(fid_in_d)]
    return err_min, d_best, thr_best


def get_state(enp=True):
    x = round(para_cv[ion_no, 1])
    y = round(para_cv[ion_no, 2])

    if enp:
        c1 = np.array([0.] * datamw.shape[0])
        cm1 = np.array([datamw[i, y - d:y + d + 1, x - d:x + d + 1].ravel() for i in range(datamw.shape[0])])
        for j in range(cm1.shape[0]):
            ord1 = np.argsort(cm1[j, :])
            s1 = []
            for k in range(-5, -1):
                s1.append(cm1[j, ord1[k]])
            c1[j] = np.mean(s1)
    else:
        c1 = np.mean(np.mean(datamw[:, y-d:y+d+1, x-d:x+d+1], 2), 1)

    return np.count_nonzero(c1 > thr) / len(c1)

chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
durations = ((1,), (1,), (3000,), (1,), (615,), (2000,), (4438,), (1,))
body = ExportSequenceBody(chapterNames, durations)
durations, states, _ = CompileSequence(body)
data1 = get_image()

chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
durations = ((1,), (1,), (3000,), (1,), (50,), (1,), (615,), (2000,), (4438,), (1,))
body = ExportSequenceBody(chapterNames, durations)
durations, states, _ = CompileSequence(body)
data0 = get_image()

data1_mean = np.mean(data1, 0)
data0_mean = np.mean(data0, 0)
repeats = data1.shape[0]
para_cv = CVIONS_FAST(data1_mean, 1.5, 0.5)
ion_num = para_cv.shape[0]
print("ion_num",ion_num)
d_thr = np.zeros([ion_num,2])
print("err, d, thr")
for ion_no in range(ion_num):
    err, d, thr = threshold_method()
    d_thr[ion_no,0] = d
    d_thr[ion_no,1] = thr
    print(err, d, thr)
print("initial CCD status finished")


_, body = ImportSequenceFile('Sequence\\CCD355_AWG_AODrabi.seq')
durations, states, _ = CompileSequence(body)

figID = 1
plt.figure(figID)
while True:
    if not plt.fignum_exists(figID):
        break

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'RamanAG', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (3000,), (1,), (50,), (1,), (20,), (1,), (615,), (2000,), (4438,), (1,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    datamw = get_image()
    res = []
    for ion_no in range(ion_num):
        d = d_thr[ion_no,0]
        thr = d_thr[ion_no,1]
        # print(d,thr)
        res.append(get_state())
        print(para_cv.shape[0], round(para_cv[ion_no, 1]), round(para_cv[ion_no, 2]), [t, get_state()])

    plt.clf()
    plt.xlabel('Counts')
    plt.ylabel('Times')
    plt.title('%.2f  %.2f' % (np.mean(datamw), state * 100.), fontdict={'fontsize': 50})
    plt.ion()
    plt.pause(0.1)
    plt.ioff()

client_ccd.send(b'\n')
client_ccd.close()