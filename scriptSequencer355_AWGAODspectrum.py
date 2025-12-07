import matplotlib.pyplot as plt
from Sequencer import *
from Data import *
from Fit import *
import sys,os
sys.path.append('E:\\Gangxi\\20220818py-script\\AWG\\AWG_zhou')
from AWG.AWG_zhou.sequencereplay1 import *

awg = DeviceSpectrumAWG(b'TCPIP::192.168.33.28::inst0::INSTR')

logging.getLogger('Sequencer').disabled = True

_, body = ImportSequenceFile('Sequence\\355_AWG_AODrabi.seq')
durations, states, _ = CompileSequence(body)

res = []

probe = ProbeSequence(awg)
probe.a_probe = 0.05
probe.t_probe = 400
probe.f_probe = 208.695

for frq in np.arange(206.230, 206.280, 0.001):
    probe.f_probe = frq
    probe.update_waveform()
    sleep(0.1)

    # # Add the SBC pulse
    # # add_pulse_to_sbc(self, freq, amp, phase, t)
    # sbc_probe.add_pulse_to_sbc(frq, 0.85, 0, 100)
    # sbc_probe.update_sbc()

    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    # state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    count = np.mean(data)
    res.append([frq, count])
    print('%.3f %.2f' % (frq, count))

    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'RamanDDS', 'Zero', 'Detection_Count')
    # durations = ((1,), (1,), (2000,), (1,), (10,), (1,), (10000,), (1,), (800, 1, 1))
    # # ExportSequenceFile('Sequence\\Horn.seq', chapterNames, durations, exporthead=False)
    # body = ExportSequenceBody(chapterNames, durations)
    # durations, states, _ = CompileSequence(body)

    # data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    # state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    # res.append([frq, state])
    # print('%.1f %.2f' % (frq, state))

RamanCarrFile = np.array(res)

temtime = time.strftime('%Y-%m-%d-%H-%M-%S')
name = '355_AWGspectrum' + str(temtime)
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
plt.ylabel('State')
# plt.title('355 Scan Frequency\n%s = %.1f kHz,  %s = %.1f MHz,  %s = %.1f us' %
#           (r'$\Omega$', omg * 1e3, r'$f_{0}$', f0, r't', t))
plt.title("355 spectrum")
plt.show()