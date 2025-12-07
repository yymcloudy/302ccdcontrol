import matplotlib.pyplot as plt
import numpy as np

from Sequencer import *
import socket
from Data import *
from Fit import *
from Sequencer355AWGcount_equal_difference_sideband_rabitime import *
import sys,os
sys.path.append('E:\\Gangxi\\20220818py-script\\AWG\\AWG_zhou')
from AWG.AWG_zhou.sequencereplay_2frq import *

awg = DeviceSpectrumAWG(b'TCPIP::192.168.33.28::inst0::INSTR')
sbc_probe = SbcProbeSequence(awg)

res = []

sbc_probe = SbcProbeSequence(awg)
# Add the SBC pulse
# add_pulse_to_sbc(self, freq, amp, phase, t)
comx = 237.619
comy = 237.949

comx_s = 237.640
comy_s = 238.970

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

equal_difference_awg(15, 30, 50, 10, 0.025, 3, comx, comy)
# equal_difference_awg_s(10, 30, 50, 10, 0.1, 3, comx, comy, comx_s, comy_s)
sbc_probe.update_sbc()



for t in np.arange(290.1, 301, 10):

    sbc_probe.reset_probe_waveform()

# plus state sigma_x
#     carr_frq = 208.6942
#     t1 = 1.05
#     red_frq = 206.334
#     frq2 = red_frq + 0.020
#     t2 = 1.05
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1.5)
#     sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.0, t1 + 1)
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1)
#     sbc_probe.add_pulse_to_probe([red_frq, frq2], [0.45, 0.45], [0.0, 0.0], t)
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1)
#     sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.5, t2 + 1)
#     sbc_probe.update_probe()
#     sleep(0.1)
#
#     chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
#                    ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
#                    ('Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', 'Detection_Count')
#     durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
#                 generate_duration(15, 30, 50, 10) * 3 + \
#                 ((2,), (t1,), (2,), (t,), (2,), (t2,), (1,), (2000, 1, 1))

# minus state sigma_x
    carr_frq = 208.6942
    t1 = 1.05
    red_frq = 206.334
    frq2 = red_frq + 0.020
    t2 = 1.05
    sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1.5)
    sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.5, t1 + 1)
    sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1)
    sbc_probe.add_pulse_to_probe([red_frq, frq2], [0.45, 0.45], [0.0, 0.0], t)
    sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1)
    sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.5, t2 + 1)
    sbc_probe.update_probe()
    sleep(0.1)

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
                   ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
                   ('Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', 'Detection_Count')
    durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
                generate_duration(15, 30, 50, 10) * 3 + \
                ((2,), (t1,), (2,), (t,), (2,), (t2,), (1,), (2000, 1, 1))

# plus  state sigma_y
#     carr_frq = 208.6942
#     t1 = 1.05
#     red_frq = 206.334
#     frq2 = red_frq + 0.020
#     t2 = 1.05
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1.5)
#     sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.0, t1 + 1)
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1)
#     sbc_probe.add_pulse_to_probe([red_frq, frq2], [0.45, 0.45], [0.0, 0.0], t)
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1)
#     sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.75, t2 + 1)
#     sbc_probe.update_probe()
#     sleep(0.1)
#
#     chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
#                    ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
#                    ('Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', 'Detection_Count')
#     durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
#                 generate_duration(15, 30, 50, 10) * 3 + \
#                 ((2,), (t1,), (2,), (t,), (2,), (t2,), (1,), (2000, 1, 1))

# minus state sigma_y
#     carr_frq = 208.6942
#     t1 = 1.05
#     red_frq = 206.334
#     frq2 = red_frq + 0.020
#     t2 = 1.05
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1.5)
#     sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.5, t1 + 1)
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1)
#     sbc_probe.add_pulse_to_probe([red_frq, frq2], [0.45, 0.45], [0.0, 0.0], t)
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1)
#     sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.75, t2 + 1)
#     sbc_probe.update_probe()
#     sleep(0.1)
#
#     chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
#                    ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
#                    ('Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', 'Detection_Count')
#     durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
#                 generate_duration(15, 30, 50, 10) * 3 + \
#                 ((2,), (t1,), (2,), (t,), (2,), (t2,), (1,), (2000, 1, 1))

# plus  state sigma_z
#     carr_frq = 208.6942
#     t1 = 1.05
#     red_frq = 206.334
#     frq2 = red_frq + 0.020
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1.5)
#     sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.0, t1 + 1)
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1)
#     sbc_probe.add_pulse_to_probe([red_frq, frq2], [0.45, 0.45], [0.0, 0.0], t)
#     sbc_probe.update_probe()
#     sleep(0.1)
#
#     chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
#                    ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
#                    ('Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', 'Detection_Count')
#     durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
#                 generate_duration(15, 30, 50, 10) * 3 + \
#                 ((2,), (t1,), (2,), (t,), (2,), (2000, 1, 1))

# minus state sigma_z
#     carr_frq = 208.6942
#     t1 = 1.05
#     red_frq = 206.334
#     frq2 = red_frq + 0.020
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1.5)
#     sbc_probe.add_pulse_to_probe(carr_frq, 0.85, 0.5, t1 + 1)
#     sbc_probe.add_pulse_to_probe(0, 0.00, 0.0, 1)
#     sbc_probe.add_pulse_to_probe([red_frq, frq2], [0.45, 0.45], [0.0, 0.0], t)
#     sbc_probe.update_probe()
#     sleep(0.1)
#
#     chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
#                    ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
#                    ('Aod', '210M_AOM', 'Aod', '210M_AOM', 'Aod', 'Detection_Count')
#     durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
#                 generate_duration(15, 30, 50, 10) * 3 + \
#                 ((2,), (t1,), (2,), (t,), (2,), (2000, 1, 1))
# #
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    data = np.array(SequencerQuery(durations, states, 300)[0, 0, :])
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    res.append([t, state])
    print('%.1f %.2f' % (t, state))
#wgxsxz wgxsxpd wgxsxzz
RabiCarrPiFile = np.array(res)

x = RabiCarrPiFile[:, 0]
y = RabiCarrPiFile[:, 1]
x_plot = np.linspace(x[0], x[-1], 100)

# p0 = gauss_coherence_fit(RabiCarrPiFile)
# [omg, tau] = p0
# y_plot = 0.5 + (rabi_osc(omg, 0, 0, x_plot, np.pi/2) - 0.5) * np.exp(- (x_plot / tau) ** 2)
# y_plot = rabi_osc(omg, 0, 0, x_plot, 0) * np.exp(- (x_plot / tau) ** 2)

# print(omg / 2 / np.pi)

temtime = time.strftime('%Y-%m-%d-%H-%M-%S')
name = '355_rabi' + str(temtime)
BASE_PATH = "E:/Gangxi/20220818py-script/NPY"
np.save(os.path.join(BASE_PATH, name), arr= RabiCarrPiFile)

plt.plot(x, y, '.b')
# plt.plot(x_plot, y_plot, 'r')
plt.xlabel('Time(us)')
plt.ylabel('State')
# plt.title('355 Rabi Scan Time\n%s = %.1f kHz,  %s = %.1f us' %
          # (r'$\Omega/2\pi$', omg / 2 / np.pi * 1e3, r'$t_{\pi}$', np.pi / 2 / omg))
plt.show()

