import matplotlib.pyplot as plt
from Sequencer import *
import socket
from Data import *
from Fit import *

logging.getLogger('Sequencer').disabled = True

client_rs240m = socket.socket()
client_rs240m.connect(('192.168.33.3', 10018))
client_rs240m.settimeout(0.5)

MWCarr = data['MWCarr']
# MWCarr = 240.
print('cmd :SOURce:FREQuency %.8f' % MWCarr)
client_rs240m.send(b':SOURce:FREQuency %.6f\n' % (MWCarr * 1e6))
# client_rs240m.send(b':SOURce:FREQuency %.6f\n' % (100 * 1e6))
client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_rs240m.send(b':SOURce:FREQuency?\n')
    recv = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6
    if abs(recv - MWCarr) < 1e-6:
        print('recv :SOURce:FREQuency %.6f' % recv)
        break

res = []

for t in np.arange(0.1, 200, 5):
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW1', 'Zero', 'Detection_Count')
    durations = ((1,), (1,), (10000,), (1,), (30,), (1,), (t,), (1,), (2000, 1, 1))
    # ExportSequenceFile('Sequence\\Horn.seq', chapterNames, durations, exporthead=False)
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    res.append([t, state])
    print('%.1f %.2f' % (t, state))

MWCarrPiFile = np.array(res)


save({'MWCarrPiFile': MWCarrPiFile})

x = MWCarrPiFile[:, 0]
y = MWCarrPiFile[:, 1]
x_plot = np.linspace(x[0], x[-1], 100)

p0 = rabi_frequency_fit(MWCarrPiFile)
[omg] = p0
y_plot = rabi_osc(omg, 0, 0, x_plot, 0)

save({'MWCarrPi': np.pi / 2 / omg})
print(np.pi / 2 / omg)

plt.plot(x, y, '.b')
plt.plot(x_plot, y_plot, 'r')
plt.xlabel('Time(us)')
plt.ylabel('State')
plt.title('MW Scan Time\n%s = %.1f kHz,  %s = %.1f us' %
          (r'$\Omega/2\pi$', omg / 2 / np.pi * 1e3, r'$t_{\pi}$', np.pi / 2 / omg))
plt.show()
