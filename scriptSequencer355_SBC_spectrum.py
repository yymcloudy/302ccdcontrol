import matplotlib.pyplot as plt
from Sequencer import *
import socket
from Data import *
from Fit import *

logging.getLogger('Sequencer').disabled = True

client_ddsRaman = socket.socket()
client_ddsRaman.connect(('192.168.33.3', 10016))
client_ddsRaman.settimeout(0.5)

_, body = ImportSequenceFile('Sequence\\355_SBC_rabi.seq')
durations, states, _ = CompileSequence(body)

client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency?\n')
frqi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))
client_ddsRaman.send(b':SOURce:0:PROfile:0:AMPLitude?\n')
ampi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))

print(frqi)
print(ampi)

res = []

for frq in np.arange(244.50, 247.50, 0.005):
    client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency %.7f\n' % frq)
    client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency?\n')
        recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
        # print(recv)
        if abs(float(recv) - frq) < 1e-7:
            break

    time.sleep(0.1)

    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    res.append([frq, state])
    print('%.3f %.2f' % (frq, state))
    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'RamanDDS', 'Zero', 'Detection_Count')
    # durations = ((1,), (1,), (2000,), (1,), (10,), (1,), (10000,), (1,), (800, 1, 1))
    # # ExportSequenceFile('Sequence\\Horn.seq', chapterNames, durations, exporthead=False)
    # body = ExportSequenceBody(chapterNames, durations)
    # durations, states, _ = CompileSequence(body)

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
name = '355_spectrum' + str(temtime)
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