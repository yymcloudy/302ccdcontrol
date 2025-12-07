import matplotlib.pyplot as plt
import numpy as np

from Sequencer import *
import socket
from Data import *
from Fit import *
import sys,os
sys.path.append('E:\\Gangxi\\20220818py-script\\AWG\\AWG_zhou')
from AWG.AWG_zhou.sequence_replay2 import *

# awg = DeviceSpectrumAWG(b'TCPIP::192.168.33.28::inst0::INSTR')

logging.getLogger('Sequencer').disabled = True

client_ddsRaman = socket.socket()
client_ddsRaman.connect(('192.168.33.3', 10016))
client_ddsRaman.settimeout(0.5)

# _, body = ImportSequenceFile('Sequence\\355_rabi.seq')
# durations, states, _ = CompileSequence(body)

client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency?\n')
frqi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))
client_ddsRaman.send(b':SOURce:0:PROfile:0:AMPLitude?\n')
ampi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))

print(frqi)
print(ampi)

res = []

# sbc_probe = SbcProbeSequence(awg)
# # Add the SBC pulse
# # add_pulse_to_sbc(self, freq, amp, phase, t)
# for i in range(60):
#     sbc_probe.add_pulse_to_sbc(238.1200, 0.85, 0, 40)
#     sbc_probe.add_pulse_to_sbc(238.1200, 0, 0, 8)
#     sbc_probe.add_pulse_to_sbc(238.5400, 0.85, 0, 40)
#     sbc_probe.add_pulse_to_sbc(238.5400, 0, 0, 8)
# sbc_probe.update_sbc()



for frq in np.arange(238.075, 238.175, 0.001):
    client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency %.7f\n' % frq)
    client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency?\n')
        recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
        # print(recv)
        if abs(float(recv) - frq) < 1e-7:
            break

    time.sleep(0.1)
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero',) \
                   + ('RamanDDS', 'Zero', 'Pumping', 'Zero', 'RamanDDS1', 'Zero', 'Pumping', 'Zero',) * 70 +\
                   ('Zero', 'RamanAG', 'Zero', 'Detection_Count',)
    # (28,), (1,), (10,), (1,), (32,), (1,), (10,), (1,),
    durations = ((1,), (1,), (3000,), (1,), (50,), (1,), ) + \
                ((60,), (1,), (5,), (1,), (60,), (1,), (5,), (1,),) * 70 + \
                ((1,), (250,), (1,), (2000, 1, 1))
    # #
    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'RamanAG', 'Zero', 'Detection_Count')
    # durations = ((1,), (1,), (3000,), (1,), (50,), (1,), (250,), (1,), (300, 1, 1))

    # ExportSequenceFile('Sequence\\Horn.seq', chapterNames, durations, exporthead=False)
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    # state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    count = np.mean(data)
    res.append([frq, count])
    print('%.3f %.2f' % (frq,count))


    # data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    # state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    # res.append([frq, state])
    # print('%.1f %.2f' % (frq, state))


client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency %.7f\n' % frqi)
client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency?\n')
    recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
    # print(recv)
    if abs(float(recv) - frqi) < 1e-7:
        break

time.sleep(0.1)

client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency?\n')
recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
print(recv)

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