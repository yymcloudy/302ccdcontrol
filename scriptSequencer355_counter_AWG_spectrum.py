import matplotlib.pyplot as plt
import numpy as np

from Sequencer import *
import socket
from Data import *
from Fit import *
import sys,os
sys.path.append('E:\\Gangxi\\20220818py-script\\AWG\\AWG_zhou')
from AWG.AWG_zhou.sequence_replay2 import *

awg = DeviceSpectrumAWG(b'TCPIP::192.168.33.28::inst0::INSTR')

logging.getLogger('Sequencer').disabled = True

res = []

sbc_probe = SbcProbeSequence(awg)
# Add the SBC pulse
# add_pulse_to_sbc(self, freq, amp, phase, t)
comx = 237.729
comy = 238.062
for i in range(60):
    sbc_probe.add_pulse_to_sbc(comy + 0.25, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comy + 0.25, 0, 0, 18)
    sbc_probe.add_pulse_to_sbc(comx + 0.25, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comx + 0.25, 0, 0, 18)

    sbc_probe.add_pulse_to_sbc(comy + 0.2, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comy + 0.2, 0, 0, 18)
    sbc_probe.add_pulse_to_sbc(comx + 0.2, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comx + 0.2, 0, 0, 18)

    sbc_probe.add_pulse_to_sbc(comy + 0.15, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comy + 0.15, 0, 0, 18)
    sbc_probe.add_pulse_to_sbc(comx + 0.15, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comx + 0.15, 0, 0, 18)

    sbc_probe.add_pulse_to_sbc(comy + 0.1, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comy + 0.1, 0, 0, 18)
    sbc_probe.add_pulse_to_sbc(comx + 0.1, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comx + 0.1, 0, 0, 18)
    #
    sbc_probe.add_pulse_to_sbc(comy + 0.05, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comy + 0.05, 0, 0, 18)
    sbc_probe.add_pulse_to_sbc(comx + 0.05, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comx + 0.05, 0, 0, 18)

    sbc_probe.add_pulse_to_sbc(comy, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comy, 0, 0, 18)
    sbc_probe.add_pulse_to_sbc(comx, 0.85, 0, 16)
    sbc_probe.add_pulse_to_sbc(comx, 0, 0, 18)

sbc_probe.update_sbc()

# for t in np.arange(0.1, 600, 20):
#     sbc_probe.a_probe = 0.85
#     sbc_probe.t_probe = 0.1
#     sbc_probe.f_probe = 238.154
#     sbc_probe.update_time(t)
#     sleep(0.1)
for frq in np.arange(241.430, 241.730, 0.001):
    # Scan the probe pulse
    sbc_probe.a_probe = 0.1
    sbc_probe.t_probe = 500
    sbc_probe.f_probe = 238.120
    sbc_probe.update_freq(frq)
    sleep(0.1)
    # #
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
                   ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 60 + \
                   ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 60 + \
                   ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 60 + \
                   ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 60 + \
                   ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 60 + \
                   ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 60 + \
                   ('SBC', 'Zero', 'Detection_Count',)
    # (28,), (1,), (10,), (1,), (32,), (1,), (10,), (1,),
    durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (39,),) + \
                ((17,), (1,), (15,), (1,), (17,), (1,), (15,), (1,),) * 60 + \
                ((17,), (1,), (15,), (1,), (17,), (1,), (15,), (1,),) * 60 + \
                ((17,), (1,), (15,), (1,), (17,), (1,), (15,), (1,),) * 60 + \
                ((17,), (1,), (15,), (1,), (17,), (1,), (15,), (1,),) * 60 + \
                ((17,), (1,), (15,), (1,), (17,), (1,), (15,), (1,),) * 60 + \
                ((17,), (1,), (15,), (1,), (17,), (1,), (15,), (1,),) * 60 + \
                ((400,), (1,), (2000, 1, 1))

    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    # state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    count = np.mean(data)
    res.append([frq, count])
    print('%.3f %.2f' % (frq,count))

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