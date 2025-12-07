import matplotlib.pyplot as plt
from Sequencer import *
import socket
from Data import *
from Fit import *
import sys,os
sys.path.append('E:\\Gangxi\\20220818py-script\\AWG\\AWG_zhou')
from AWG.AWG_zhou.sequence_replay2 import *

awg = DeviceSpectrumAWG(b'TCPIP::192.168.33.28::inst0::INSTR')
probe = ProbeSequence(awg)
probe.a_probe = 0.85
probe.t_probe = 500
probe.f_probe = 240.0203
probe.update_waveform()

logging.getLogger('Sequencer').disabled = True

res = []

for t in np.arange(0.01, 20, 0.5):
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero', 'SBC', 'Zero', 'Detection_Count')
    durations = ((1,), (1,), (3000,), (1,), (20,), (1,), (1,), (40,), (t,), (1,), (2000, 1, 1))
    # ExportSequenceFile('Sequence\\Horn.seq', chapterNames, durations, exporthead=False)
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    res.append([t, state])
    print('%.1f %.2f' % (t, state))

    # count = np.mean(data)
    # res.append([t, count])
    # print('%.3f %.2f' % (t,count))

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

