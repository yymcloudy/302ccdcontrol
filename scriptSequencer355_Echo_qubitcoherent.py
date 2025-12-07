import matplotlib.pyplot as plt
from Sequencer import *
import socket
from Data import *
from Fit import *
import os

logging.getLogger('Sequencer').disabled = True

client_rs240m = socket.socket()
client_rs240m.connect(('192.168.33.3', 10018))
client_rs240m.settimeout(0.5)

client_rs240m.send(b':SOURce:FREQuency?\n')
frqrs = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6

client_ddsRaman = socket.socket()
client_ddsRaman.connect(('192.168.33.3', 10016))
client_ddsRaman.settimeout(0.5)

client_ddsRaman.send(b':SOURce:3:PROfile:0:FREQuency?\n')
frqi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))
client_ddsRaman.send(b':SOURce:3:PROfile:0:AMPLitude?\n')
ampi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))

print(frqi)
print(ampi)

# frq = frqrs
# frq = 240.015
# client_ddsRaman.send(b':SOURce:2:PROfile:0:FREQuency %.7f\n' % frq)
# client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
#
# while True:
#     client_ddsRaman.send(b':SOURce:2:PROfile:0:FREQuency?\n')
#     recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
#     # print(recv)
#     if abs(float(recv) - frq) < 1e-7:
#         break

time.sleep(0.1)
# _, body = ImportSequenceFile('Sequence\\355_rabi.seq')
# durations, states, _ = CompileSequence(body)

res = []

for t in np.arange(0.01, 3000, 100):
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero',) \
                   + ('RamanDDS', 'Zero', 'Pumping', 'Zero', 'RamanDDS1', 'Zero', 'Pumping', 'Zero',) * 30 + \
                   ('RamanAG', 'Zero', 'RamanAG', 'Zero', 'RamanAG', 'Zero', 'Detection_Count',)
    # (28,), (1,), (10,), (1,), (32,), (1,), (10,), (1,),
    durations = ((1,), (1,), (3000,), (1,), (10,), (1,), ) + \
                ((20,), (1,), (10,), (1,), (20,), (1,), (10,), (1,),) * 30 + \
                ((5,), (t,), (10,), (t,), (15,), (1,), (2000, 1, 1))
    # ExportSequenceFile('Sequence\\Horn.seq', chapterNames, durations, exporthead=False)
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

BASE_PATH = "E:/Gangxi/20220818py-script/NPY"
np.save(os.path.join(BASE_PATH,"count_pro_qubit_Coherent3"), arr= RabiCarrPiFile)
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

