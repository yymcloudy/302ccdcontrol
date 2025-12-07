import matplotlib.pyplot as plt
from Sequencer import *
import socket
from Data import *
from Fit import *

logging.getLogger('Sequencer').disabled = True

client_rs240m = socket.socket()
client_rs240m.connect(('192.168.33.3', 10018))
client_rs240m.settimeout(0.5)

_, body = ImportSequenceFile('Sequence\\MW.seq')
durations, states, _ = CompileSequence(body)

client_rs240m.send(b':SOURce:FREQuency?\n')
frqi = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6

res = []

for frq in np.arange(239.98, 240.08, 0.002):
    client_rs240m.send(b':SOURce:FREQuency %.6f\n' % (frq * 1e6))
    client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_rs240m.send(b':SOURce:FREQuency?\n')
        recv = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6
        if abs(recv - frq) < 1e-6:
            break

    time.sleep(0.1)

    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    res.append([frq, state])
    print('%.3f %.2f' % (frq, state))

print('cmd :SOURce:FREQuency %.6f' % frqi)
client_rs240m.send(b':SOURce:FREQuency %.6f\n' % (frqi * 1e6))
client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_rs240m.send(b':SOURce:FREQuency?\n')
    recv = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6
    if abs(recv - frqi) < 1e-6:
        print('recv :SOURce:FREQuency %.6f' % recv)
        break

MWCarrFile = np.array(res)

temtime = time.strftime('%Y-%m-%d-%H-%M-%S')
name = 'Scan_MV_frq' + str(temtime)
BASE_PATH = "E:/Gangxi/20220818py-script/NPY"
np.save(os.path.join(BASE_PATH, name), arr= MWCarrFile)
print(MWCarrFile)

# save({'MWCarrFile': MWCarrFile})

x = MWCarrFile[:, 0]
y = MWCarrFile[:, 1]
x_plot = np.linspace(x[0], x[-1], 100)

p0 = drive_frequency_fit(MWCarrFile)
[omg, f0, t] = p0
y_plot = rabi_osc(omg, x_plot, f0, t, 0)

save({'MWCarr': f0})

plt.plot(x, y, '.b')
plt.plot(x_plot, y_plot, 'r')
plt.xlabel('Frequency(MHz)')
plt.ylabel('State')
plt.title('MW Scan Frequency\n%s = %.1f kHz,  %s = %.1f MHz,  %s = %.1f us' %
          (r'$\Omega$', omg * 1e3, r'$f_{0}$', f0, r't', t))
plt.show()
