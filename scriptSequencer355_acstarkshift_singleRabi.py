import matplotlib.pyplot as plt
from Sequencer import *
import socket
from Data import *
from Fit import *

logging.getLogger('Sequencer').disabled = True

# client_rs240m = socket.socket()
# client_rs240m.connect(('192.168.33.3', 10018))
# client_rs240m.settimeout(0.5)
#
# client_rs240m.send(b':SOURce:FREQuency?\n')
# frqrs = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6
#
# client_ddsRaman = socket.socket()
# client_ddsRaman.connect(('192.168.33.3', 10016))
# client_ddsRaman.settimeout(0.5)
#
# client_ddsRaman.send(b':SOURce:2:FREQuency?\n')
# frqi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))
# client_ddsRaman.send(b':SOURce:2:AMPLitude?\n')
# ampi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))
#
# print(frqi)
# print(ampi)
#
# frq = frqrs
# client_ddsRaman.send(b':SOURce:2:FREQuency %.7f\n' % frq)
# client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
#
# while True:
#     client_ddsRaman.send(b':SOURce:2:FREQuency?\n')
#     recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
#     # print(recv)
#     if abs(float(recv) - frq) < 1e-7:
#         break
#
# time.sleep(0.1)
# _, body = ImportSequenceFile('Sequence\\355_rabi.seq')
# durations, states, _ = CompileSequence(body)

res = []

for t in np.arange(0.1, 40000, 2000):
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW', 'Zero', 'Raman240', 'Zero', 'MW', 'Zero',  'Detection_Count')
    durations = ((1,), (1,), (3000,), (1,), (10,), (1,), (30,), (1,), (t,), (1,), (30,), (1,), (2000, 1, 1))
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

p0 = rabi_frequency_fit(RabiCarrPiFile)
[omg] = p0
y_plot = rabi_osc(omg, 0, 0, x_plot, 0)

plt.plot(x, y, '.b')
plt.plot(x_plot, y_plot, 'r')
plt.xlabel('Time(us)')
plt.ylabel('State')
plt.title('355 Single_Rabi Scan Time\n%s = %.1f kHz,  %s = %.1f us' %
          (r'$\Omega/2\pi$', omg / 2 / np.pi * 1e3, r'$t_{\pi}$', np.pi / 2 / omg))
plt.show()

