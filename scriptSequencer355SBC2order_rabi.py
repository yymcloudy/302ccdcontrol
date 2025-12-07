import matplotlib.pyplot as plt
from Sequencer import *
import socket
from Data import *
from Fit import *

logging.getLogger('Sequencer').disabled = True

client_ddsRaman = socket.socket()
client_ddsRaman.connect(('192.168.33.3', 10016))
client_ddsRaman.settimeout(0.5)

client_ddsRaman.send(b':SOURce:3:PROfile:0:FREQuency?\n')
frqi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))
client_ddsRaman.send(b':SOURce:3:PROfile:0:AMPLitude?\n')
ampi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))

print(frqi)
print(ampi)

# frq = 241.733
# client_ddsRaman.send(b':SOURce:2:PROfile:0:FREQuency %.7f\n' % frq)
# client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
#
# while True:
#     client_ddsRaman.send(b':SOURce:2:PROfile:0:FREQuency?\n')
#     recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
#     # print(recv)
#     if abs(float(recv) - frq) < 1e-7:
#         break

# time.sleep(0.1)

res = []

for t in np.arange(0.01, 200, 20):
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero',) \
                   + ('RamanDDS', 'Zero', 'Pumping', 'Zero',) * 50 + \
                   ('RamanDDS1', 'Zero', 'Pumping', 'Zero',) * 5 + \
                   ('RamanDDS', 'Zero', 'Pumping', 'Zero',) * 50 + \
                   ('Zero', 'RamanDDS', 'Zero', 'Detection_Count',)
    # (28,), (1,), (10,), (1,), (32,), (1,), (10,), (1,),
    durations = ((1,), (1,), (3000,), (1,), (50,), (1,), ) + \
                ((35,), (1,), (5,), (1,), ) * 50 + \
                ((100,), (1,), (5,), (1,),) * 5 + \
                ((35,), (1,), (5,), (1,),) * 50 + \
                ((1,), (t,), (1,), (2000, 1, 1))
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
# x_plot = np.linspace(x[0], x[-1], 100)

# p0 = gauss_coherence_fit(RabiCarrPiFile)
# [omg, tau] = p0
# y_plot = 0.5 + (rabi_osc(omg, 0, 0, x_plot, np.pi/2) - 0.5) * np.exp(- (x_plot / tau) ** 2)

# print(omg / 2 / np.pi)

temtime = time.strftime('%Y-%m-%d-%H-%M-%S')
name = '355_SBCrabi' + str(temtime)
BASE_PATH = "E:/Gangxi/20220818py-script/NPY"
np.save(os.path.join(BASE_PATH, name), arr= RabiCarrPiFile)

plt.plot(x, y, '.b')
# plt.plot(x_plot, y_plot, 'r')
plt.xlabel('Time(us)')
plt.ylabel('State')
# plt.title('355 Rabi Scan Time\n%s = %.1f kHz,  %s = %.1f us' %
          # (r'$\Omega/2\pi$', omg / 2 / np.pi * 1e3, r'$t_{\pi}$', np.pi / 2 / omg))
plt.show()

