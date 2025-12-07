import matplotlib.pyplot as plt
import numpy as np

from Sequencer import *
import socket
from Data import *
from Fit import *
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
comx = 237.610
comy = 237.944


comx_s = 237.623
comy_s = 238.948

# def equal_difference_awg(start_t, end_t, n, pump_t, frq_deta, number, comx, comy):#start_t 为初始的红边带时间, end_t 为末态红边带时间， n为序列次数, pump_t是pumping时间, frq_deta是频率间距, number是加入的次数
#     deta = (end_t - start_t)/(n-1)
#     for i in range(n):
#         for j in range(number - 1, -1, -1):
#             sbc_probe.add_pulse_to_sbc((comy + j*frq_deta), 0.85, 0, (start_t + i * deta))
#             sbc_probe.add_pulse_to_sbc((comy + j*frq_deta), 0, 0, (pump_t+2))
#             sbc_probe.add_pulse_to_sbc((comx + j*frq_deta), 0.85, 0, (start_t + i * deta))
#             sbc_probe.add_pulse_to_sbc((comx + j*frq_deta), 0, 0, (pump_t + 2))

def equal_difference_awg(start_t, end_t, n, pump_t, frq_deta, number, comx, comy):#start_t 为初始的红边带时间, end_t 为末态红边带时间， n为序列次数, pump_t是pumping时间, frq_deta是频率间距, number是加入的次数
    deta = (end_t - start_t)/(n-1)
    for j in range(number - 1, -1, -1):
        for i in range(n):
            sbc_probe.add_pulse_to_sbc((comy + j*frq_deta), 0.85, 0, (start_t + i * deta))
            sbc_probe.add_pulse_to_sbc((comy + j*frq_deta), 0, 0, (pump_t+2))
            sbc_probe.add_pulse_to_sbc((comx + j*frq_deta), 0.85, 0, (start_t + i * deta))
            sbc_probe.add_pulse_to_sbc((comx + j*frq_deta), 0, 0, (pump_t + 2))


# def equal_difference_awg_s(start_t, end_t, n, pump_t, frq_deta, number, comx, comy, comx_s, comy_s):#start_t 为初始的红边带时间, end_t 为末态红边带时间， n为序列次数, pump_t是pumping时间, frq_deta是频率间距, number是加入的次数
#     deta = (end_t - start_t)/(n-1)
#     for i in range(n):
#         for j in range(number - 1, -1, -1):
#             sbc_probe.add_pulse_to_sbc((comy + j*frq_deta), 0.85, 0, (start_t + i * deta))
#             sbc_probe.add_pulse_to_sbc((comy + j*frq_deta), 0, 0, (pump_t+2))
#             sbc_probe.add_pulse_to_sbc((comx + j*frq_deta), 0.85, 0, (start_t + i * deta))
#             sbc_probe.add_pulse_to_sbc((comx + j*frq_deta), 0, 0, (pump_t + 2))
#         sbc_probe.add_pulse_to_sbc(comy_s, 0.85, 0, (start_t + i * deta))
#         sbc_probe.add_pulse_to_sbc(comy_s, 0, 0, (pump_t + 2))
#         sbc_probe.add_pulse_to_sbc(comx_s, 0.85, 0, (start_t + i * deta))
#         sbc_probe.add_pulse_to_sbc(comx_s, 0, 0, (pump_t + 2))

# def equal_difference_awg_s(start_t, end_t, n, pump_t, frq_deta, number, comx, comy, comx_s, comy_s):#start_t 为初始的红边带时间, end_t 为末态红边带时间， n为序列次数, pump_t是pumping时间, frq_deta是频率间距, number是加入的次数
#     deta = (end_t - start_t)/(n-1)
#     for i in range(n):
#         for j in range(number - 1, -1, -1):
#             sbc_probe.add_pulse_to_sbc((comy + j*frq_deta), 0.85, 0, (start_t + i * deta))
#             sbc_probe.add_pulse_to_sbc((comy + j*frq_deta), 0, 0, (pump_t+2))
#             sbc_probe.add_pulse_to_sbc((comx + j*frq_deta), 0.85, 0, (start_t + i * deta))
#             sbc_probe.add_pulse_to_sbc((comx + j*frq_deta), 0, 0, (pump_t + 2))
#     for i in range(2):
#         sbc_probe.add_pulse_to_sbc(comy_s, 0.85, 0, start_t)
#         sbc_probe.add_pulse_to_sbc(comy_s, 0, 0, (pump_t + 2))
#         sbc_probe.add_pulse_to_sbc(comx_s, 0.85, 0, end_t)
#         sbc_probe.add_pulse_to_sbc(comx_s, 0, 0, (pump_t + 2))


# equal_difference_awg(10, 50, 50, 10, 0.1, 1, comx_s, comy_s)
equal_difference_awg(15, 30, 50, 10, 0.025, 1, comx, comy)
# equal_difference_awg_s(10, 20, 50, 10, 0.08, 3, comx, comy, comx_s, comy_s)
sbc_probe.update_sbc()

for frq in np.arange(206.290, 206.350, 0.001):
    # Scan the probe pulse
    sbc_probe.reset_probe_waveform()
    carr_frq = 208.694
    carr_t = 4.5
    red_frq = frq
    sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0, carr_t + 1.5)
    sbc_probe.add_pulse_to_probe(red_frq, 0.05, 0, 500)
    sbc_probe.update_probe()
    sleep(0.1)
    # #
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
                   ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 1 + \
                   ('Zero', '210M_AOM', 'Zero', '210M_AOM', 'Zero', 'Detection_Count')
    durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
                generate_duration(15, 30, 50, 10) * 1 + \
                ((1,), (4.5,), (1,), (500,), (1,), (2000, 1, 1))

    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
    #                ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
    #                ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 2 + \
    #                ('SBC', 'Zero', 'Detection_Count',)
    # durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (39,),) + \
    #             generate_duration(10, 20, 50, 10) * 3 + \
    #             ((10,), (1,), (10,), (1,), (20,), (1,), (10,), (1,),) * 2 +\
    #             ((500,), (1,), (2000, 1, 1))


    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    # state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    count = np.mean(data)
    res.append([frq, count])
    print('%.3f %.2f' % (frq, count))

    # res.append([t, count])
    # print('%.3f %.2f' % (t,count))


    # data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    # state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    # res.append([frq, state])
    # print('%.1f %.2f' % (frq, state))


RamanCarrFile = np.array(res)

temtime = time.strftime('%Y-%m-%d-%H-%M-%S')
name = '355_spectrum_count' + str(temtime)
BASE_PATH = "E:/Gangxi/20220818py-script/NPY"
np.save(os.path.join(BASE_PATH, name), arr= RamanCarrFile)

x = RamanCarrFile[:, 0]
y = RamanCarrFile[:, 1]
# x_plot = np.linspace(x[0], x[-1], 100)
#
# p0 = drive_frequency_fit(RamanCarrFile)
# [omg, f0, t] = p0
# y_plot = rabi_osc(omg, x_plot, f0, t, 0)

plt.plot(x, y, '.b')
# plt.plot(x_plot, y_plot, 'r')
plt.xlabel('Frequency(MHz)')
plt.ylabel('count')
# plt.title('355 Scan Frequency\n%s = %.1f kHz,  %s = %.1f MHz,  %s = %.1f us' %
#           (r'$\Omega$', omg * 1e3, r'$f_{0}$', f0, r't', t))
plt.title("355 spectrum")
plt.show()