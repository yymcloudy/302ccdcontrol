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
MWDetuning = data['MWDetuning']
MWCarrPi = data['MWCarrPi']
print(MWCarrPi)

# MWCarr = MWCarr - 4e-5
# save({'MWCarr': MWCarr})

print('cmd :SOURce:FREQuency %.6f' % MWCarr)
client_rs240m.send(b':SOURce:FREQuency %.6f\n' % (MWCarr * 1e6))
client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_rs240m.send(b':SOURce:FREQuency?\n')
    recv = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6
    if abs(recv - MWCarr) < 1e-6:
        print('recv :SOURce:FREQuency %.6f' % recv)
        break

res = []

for t in np.arange(0.1, 500000+1, 100000):
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'ShutterOff', 'MW_ShutterOff', 'ShutterOff', 'MW_ShutterOff', 'ShutterOff', 'MW_ShutterOff', 'ShutterOn', 'Detection_Count')
    durations = ((1,), (1,), (50000,), (1,), (50,), (10000,), (MWCarrPi/2,), (t,), (MWCarrPi,), (t,), (MWCarrPi*3/2,), (10000,), (2000, 1, 1))
    # ExportSequenceFile('Sequence\\HornEcho.seq', chapterNames, durations, exporthead=False)
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    res.append([t, state])
    print('%.1f %.2f' % (t, state))

MWEchoFile = np.array(res)
save({'MWEchoFile': MWEchoFile})

x = MWEchoFile[:, 0]
y = MWEchoFile[:, 1]
x_plot = np.linspace(x[0], x[-1], 100)

p0 = gauss_coherence_fit(MWEchoFile)
[omg] = p0
y_plot = rabi_osc(omg, 0, 0, x_plot, np.pi/2)

# save({'MWDetuning': omg / 2 / np.pi})

plt.plot(x, y, '.b')
plt.plot(x_plot, y_plot, 'r')
plt.xlabel('Time(us)')
plt.ylabel('State')
plt.title('MW Ramsey Scan Time\n%s = %.1f kHz,  %s = %.1f us' %
          (r'$\Omega/2\pi$', omg / 2 / np.pi * 1e3, r'$t_{\pi}$', np.pi / 2 / omg))
plt.show()
