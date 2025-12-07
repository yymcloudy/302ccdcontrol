import socket
from Sequencer import *
from Data import *
from CVIONS import *
from Sequencer355AWGcount_equal_difference_sideband_rabitime import *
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
comx = 237.623
comy = 237.945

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

equal_difference_awg(10, 20, 50, 10, 0.08, 3, comx, comy)
sbc_probe.update_sbc()

logging.getLogger('Sequencer').disabled = True

client_ccd = socket.socket()
client_ccd.connect(('192.168.32.200', 10030))
client_ccd.settimeout(None)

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
durations = ((1,), (1,), (5000,), (1,), (615,), (2000,), (4438,), (50000,))
body = ExportSequenceBody(chapterNames, durations)
durations, states, _ = CompileSequence(body)
image = get_image()
np.save("CCDData\\355CarrierRabiScanTime_Detection.npy", image)

chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (615,), (2000,), (4438,), (50000,))
body = ExportSequenceBody(chapterNames, durations)
durations, states, _ = CompileSequence(body)
image = get_image()
np.save("CCDData\\355CarrierRabiScanTime_Pumping.npy", image)

for t in np.arange(0.1, 10, 10):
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

    # # # plus  state sigma_y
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
    image = get_image()
    np.save("CCDData\\355CarrierRabiScanTime_%.1f_CR.npy" % t, image)

    print('%.1f Finish' % t)


client_ccd.send(b'\n')
client_ccd.close()
