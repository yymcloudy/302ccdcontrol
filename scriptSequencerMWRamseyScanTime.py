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
print(MWCarr)
print(MWDetuning)
# MWCarr = 240.0203
MWCarr = MWCarr + 2*1.68312993260563e-05 + 1.0e-05
# MWCarr = MWCarr - 4e-6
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

for t in np.arange(0.1, 200000+1, 10000):
    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'ShutterOff', 'MW_ShutterOff', 'ShutterOff', 'MW_ShutterOff', 'ShutterOn', 'Detection_Count')
    # durations = ((1,), (1,), (10000,), (1,), (50,), (10000,), (MWCarrPi/2,), (t,), (MWCarrPi/2,), (10000,), (2000, 1, 1))
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'MW1', 'Zero', 'MW1', 'Detection_Count')
    durations = ((1,), (1,), (10000,), (1,), (50,), (MWCarrPi/2,), (t,), (MWCarrPi/2,), (2000, 1, 1))
    # ExportSequenceFile('Sequence\\Horn.seq', chapterNames, durations, exporthead=False)
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    res.append([t, state])
    print('%.1f %.2f' % (t, state))

MWDetuningFile = np.array(res)

temtime = time.strftime('%Y-%m-%d-%H-%M-%S')
name = 'Scan_MV_Ramsey' + str(temtime)
BASE_PATH = "E:/Gangxi/20220818py-script/NPY"
np.save(os.path.join(BASE_PATH, name), arr= MWDetuningFile)
print(MWDetuningFile)

save({'MWDetuningFile': MWDetuningFile})

x = MWDetuningFile[:, 0]
y = MWDetuningFile[:, 1]
x_plot = np.linspace(x[0], x[-1], 100)

p0 = gauss_coherence_fit(MWDetuningFile)
[omg, tau] = p0
y_plot = 0.5 + (rabi_osc(omg, 0, 0, x_plot, np.pi/2) - 0.5) * np.exp(- (x_plot / tau) ** 2)

print(omg / 2 / np.pi)
save({'MWDetuning': omg / 2 / np.pi})

plt.plot(x, y, '.b')
plt.plot(x_plot, y_plot, 'r')
plt.xlabel('Time(us)')
plt.ylabel('State')
plt.title('MW Ramsey Scan Time\n%s = %.1f kHz,  %s = %.1f us' %
          (r'$\Omega/2\pi$', omg / 2 / np.pi * 1e3, r'$t_{\pi}$', np.pi / 2 / omg))
plt.show()