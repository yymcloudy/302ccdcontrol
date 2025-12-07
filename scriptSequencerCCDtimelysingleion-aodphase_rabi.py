import socket
import time

import numpy as np
from matplotlib import pyplot as plt
from Sequencer import *
from Data import *
from CVIONS import *
from Sequencer355AWGcount_equal_difference_sideband_rabitime import *
import sys,os
sys.path.append('E:\\Gangxi\\20220818py-script\\AWG\\AWG_zhou')
from AWG.AWG_zhou.sequencereplay1 import *

awg = DeviceSpectrumAWG(b'TCPIP::192.168.33.28::inst0::INSTR')
sbc_probe = SbcProbeSequence(awg)

res = []

sbc_probe = SbcProbeSequence(awg)
# Add the SBC pulse
# add_pulse_to_sbc(self, freq, amp, phase, t)
comx = 237.555
comy = 238.053

comx_s = 237.640
comy_s = 238.970

def equal_difference_awg(start_t, end_t, n, pump_t, frq_deta, number, comx, comy):#start_t 为初始的红边带时间, end_t 为末态红边带时间， n为序列次数, pump_t是pumping时间, frq_deta是频率间距, number是加入的次数
    deta = (end_t - start_t)/(n-1)
    for i in range(n):
        for j in range(number - 1, -1, -1):
            sbc_probe.add_pulse_to_sbc((comy + j*frq_deta), 0.85, 0, (start_t + i * deta))
            sbc_probe.add_pulse_to_sbc((comy + j*frq_deta), 0, 0, (pump_t+2))
            sbc_probe.add_pulse_to_sbc((comx + j*frq_deta), 0.85, 0, (start_t + i * deta))
            sbc_probe.add_pulse_to_sbc((comx + j*frq_deta), 0, 0, (pump_t + 2))

logging.getLogger('Sequencer').disabled = True

client_ccd = socket.socket()
client_ccd.connect(('192.168.32.200', 10030))
client_ccd.settimeout(None)

equal_difference_awg(10, 20, 50, 10, 0.08, 3, comx, comy)
sbc_probe.update_sbc()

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


def state(datac, ion_no, para_th):
    x = round(para_th[ion_no, 0])
    y = round(para_th[ion_no, 1])
    d = round(para_th[ion_no, 3])
    thre = round(para_th[ion_no, 2])
    cc = np.array([0.] * datac.shape[0])
    cm1 = np.array([datac[i, y - d:y + d + 1, x - d:x + d + 1].ravel() for i in range(datac.shape[0])])
    # 按照data1的repeat进行分组
    for j in range(cm1.shape[0]):
        ord1 = np.argsort(cm1[j, :])
        # 将每个分组里面的(2d+1)^2的离子数据集合进行升序列排列，输出值为index
        s1 = []
        for k in range(-5, -1):
            # 选取数值次最大的四个数据，去掉了最大数据
            s1.append(cm1[j, ord1[k]])
        cc[j] = np.mean(s1)

    state_c = np.count_nonzero(cc > thre) / len(cc)
    print(state_c)
    return state_c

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
# plt.imshow(data1_mean)
# plt.show()
# exit()
ion_num = para_cv.shape[0]
print("ion_num",ion_num)
para_th = np.zeros([ion_num,4])
print("x, y, err, d, thr")
for ion_no in range(ion_num):
    err, d, thr = threshold_method()
    x = round(para_cv[ion_no, 1])
    y = round(para_cv[ion_no, 2])
    para_th[ion_no, 3] = d
    para_th[ion_no, 2] = thr
    para_th[ion_no, 1] = y
    para_th[ion_no, 0] = x
    print(x, y, err, d, thr)
print("initial CCD status finished")

ion_no = 1

res = []

plt.ion()

figure, ax = plt.subplots(figsize=(8, 6))
palette = plt.get_cmap('Set1')
plt.title("355 Raman Rabi", fontsize=25)
plt.xlabel('Time(us)', fontsize=18)
plt.ylabel('State', fontsize=18)
ax.set_autoscaley_on(True)
ax.grid()

for t in np.arange(0.1, 300, 5):
    sbc_probe.reset_probe_waveform()

    # plus state sigma_x
    # carr_frq = 208.695
    # t1 = 1.5
    # red_frq = 206.397
    # t2 = 1.5
    # sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1.5)
    # sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0, t1 + 1)
    # sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1)
    # sbc_probe.add_pulse_to_probe(red_frq, 0.85, 0, t + 1)
    # sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1)
    # sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.5, t2 + 1)
    # sbc_probe.update_probe()
    # sleep(0.1)
    #
    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
    #                ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
    #                ('Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', 'CCD', 'Detection', 'Zero', 'Cooling')
    # durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
    #             generate_duration(10, 20, 50, 10) * 3 + \
    #             ((2,), (t1,), (2,), (t,), (2,), (t2,), (1,), (615,), (2000,), (4438,), (50000,))

    # minus state sigma_x
    # carr_frq = 208.695
    # t1 = 1.5
    # red_frq = 206.397
    # t2 = 1.5
    # sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1.5)
    # sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.5, t1 + 1)
    # sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1)
    # sbc_probe.add_pulse_to_probe(red_frq, 0.85, 0, t + 1)
    # sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1)
    # sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.5, t2 + 1)
    # sbc_probe.update_probe()
    # sleep(0.1)
    #
    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
    #                ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
    #                ('Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', 'CCD', 'Detection', 'Zero', 'Cooling')
    # durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
    #             generate_duration(10, 20, 50, 10) * 3 + \
    #             ((2,), (t1,), (2,), (t,), (2,), (t2,), (1,), (615,), (2000,), (4438,), (50000,))

    # # plus  state sigma_y
    # carr_frq = 208.695
    # t1 = 1.5
    # red_frq = 206.397
    # t2 = 1.5
    # sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1.5)
    # sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0, t1 + 1)
    # sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1)
    # sbc_probe.add_pulse_to_probe(red_frq, 0.85, 0, t + 1)
    # sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1)
    # sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.75, t2 + 1)
    # sbc_probe.update_probe()
    # sleep(0.1)
    #
    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
    #                ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
    #                ('Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', 'CCD', 'Detection', 'Zero', 'Cooling')
    # durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
    #             generate_duration(10, 20, 50, 10) * 3 + \
    #             ((2,), (t1,), (2,), (t,), (2,), (t2,), (1,), (615,), (2000,), (4438,), (50000,))

    # # minus state sigma_y
    carr_frq = 208.695
    t1 = 1.5
    red_frq = 206.397
    t2 = 1.5
    sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1.5)
    sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.5, t1 + 1)
    sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1)
    sbc_probe.add_pulse_to_probe(red_frq, 0.85, 0, t + 1)
    sbc_probe.add_pulse_to_probe(0, 0.00, 0, 1)
    sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.75, t2 + 1)
    sbc_probe.update_probe()
    sleep(0.1)

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
                   ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
                   ('Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
                generate_duration(10, 20, 50, 10) * 3 + \
                ((2,), (t1,), (2,), (t,), (2,), (t2,), (1,), (615,), (2000,), (4438,), (50000,))

    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    datac = get_image()
    statec = state(datac, ion_no, para_th)
    print(para_cv.shape[0], round(para_cv[ion_no, 1]), round(para_cv[ion_no, 2]), [t, statec])
    res.append([t, statec])
    RamanCarrPiFile = np.array(res)

    x = RamanCarrPiFile[:, 0]
    y1 = RamanCarrPiFile[:, 1]
    # datac_mean = np.mean(datac, 0)
    # plt.imshow(datac_mean)
    # plt.show()
    print('%.1f Finish' % t)
    # plt.clf()
    plt.plot(x, y1, marker='o', color=palette(0))
    figure.canvas.draw()

    figure.canvas.flush_events()
    time.sleep(0.1)
print('detect over')
temtime = time.strftime('%Y-%m-%d-%H-%M-%S')
name = '355_CCDrevolution_rabi' + str(temtime)
BASE_PATH = "E:/Gangxi/20220818py-script/NPY"
np.save(os.path.join(BASE_PATH, name), arr= RamanCarrPiFile)
plt.ioff()
plt.show()

client_ccd.send(b'\n')
client_ccd.close()
