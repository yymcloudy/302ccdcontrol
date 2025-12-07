import matplotlib.pyplot as plt
from Sequencer import *
import socket
from Data import *
from Fit import *
import sys,os
sys.path.append('E:\\Gangxi\\20220818py-script\\AWG\\AWG_zhou')
from AWG.AWG_zhou.sequence_replay2 import *

logging.getLogger('Sequencer').disabled = True

awg = DeviceSpectrumAWG(b'TCPIP::192.168.33.28::inst0::INSTR')
sbc_probe = SbcProbeSequence(awg)

res = []

sbc_probe = SbcProbeSequence(awg)
# Add the SBC pulse
# add_pulse_to_sbc(self, freq, amp, phase, t)

comx = 237.624
dura_x = 12
comy = 237.945
dura_y = 12
pump_t = 10
awg_x = dura_x + 1
awg_y = dura_y + 1
awg_pump = pump_t + 3
for i in range(60):
    sbc_probe.add_pulse_to_sbc(comy, 0.85, 0, dura_y)
    sbc_probe.add_pulse_to_sbc(comy, 0, 0, awg_pump)
    sbc_probe.add_pulse_to_sbc(comx, 0.85, 0, dura_x)
    sbc_probe.add_pulse_to_sbc(comx, 0, 0, awg_pump)

carr_frq = 240.0203
carr_t = 3.5
red_frq = 237.624
sbc_probe.add_pulse_to_sbc(carr_frq, 0.85, 0, carr_t + 1.5)
sbc_probe.add_pulse_to_sbc(carr_frq, 0.85, 0, 3000)
sbc_probe.update_sbc()
sleep(0.1)

res = []

for t in np.arange(0.1, 3000, 100):
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') \
                   + ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 60 + \
                   ('SBC', 'Zero', 'SBC', 'Zero', 'SBC', 'Zero', 'Detection_Count',)
    durations = ((1,), (1,), (3000,), (1,), (10,), (1,), (1,), (39,),) + \
                ((awg_y,), (1,), (pump_t,), (1,), (awg_x,), (1,), (pump_t,), (1,),) * 60 + \
                ((3.5,), (1,), (1.75,), (t,), (1.75,), (1,), (2000, 1, 1))

    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    res.append([t, state])
    print('%.1f %.2f' % (t, state))

RabiCarrPiFile = np.array(res)

x = RabiCarrPiFile[:, 0]
y = RabiCarrPiFile[:, 1]
x_plot = np.linspace(x[0], x[-1], 100)

temtime = time.strftime('%Y-%m-%d-%H-%M-%S')
name = 'count_pro_SBC_qubit_Coherent' + str(temtime)
BASE_PATH = "E:/Gangxi/20220818py-script/NPY"
np.save(os.path.join(BASE_PATH, name), arr= RabiCarrPiFile)
# p0 = gauss_coherence_fit(RabiCarrPiFile)
# [omg, tau] = p0
# y_plot = 0.5 + (rabi_osc(omg, 0, 0, x_plot, np.pi/2) - 0.5) * np.exp(- (x_plot / tau) ** 2)

# print(omg / 2 / np.pi)

# p0 = exp_decay_fit(RabiCarrPiFile)
# [tau] = p0
# y_plot = 0.5 + 0.5 * np.exp(- (x_plot / tau))

plt.plot(x, y, '.b')
# plt.plot(x_plot, y_plot, 'r')
plt.xlabel('Time(us)')
plt.ylabel('State')
# plt.title('355 Rabi Scan Time\n%s = %.1f kHz,  %s = %.1f us' %
#           (r'$\Omega/2\pi$', omg / 2 / np.pi * 1e3, r'$t_{\pi}$', np.pi / 2 / omg))
# plt.title('MW Echo Scan Time\nCoherence Time = %.1f ms' % (tau / 1e3))
plt.show()

