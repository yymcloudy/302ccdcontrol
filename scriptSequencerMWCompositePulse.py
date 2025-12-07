import matplotlib.pyplot as plt
import numpy as np

from Sequencer import *
import socket
from Data import *
from Fit import *

logging.getLogger('Sequencer').disabled = True

client_rs240m = socket.socket()
client_rs240m.connect(('192.168.33.3', 10018))
client_rs240m.settimeout(0.5)

MWCarr = data['MWCarr']
MWCarrPi = data['MWCarrPi']

print('cmd :SOURce:FREQuency %.8f' % MWCarr)
client_rs240m.send(b':SOURce:FREQuency %.6f\n' % (MWCarr * 1e6))
client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_rs240m.send(b':SOURce:FREQuency?\n')
    recv = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6
    if abs(recv - MWCarr) < 1e-6:
        print('recv :SOURce:FREQuency %.6f' % recv)
        break

res_raw_hpi = []
res_sk1_hpi = []
res_raw_2hpi = []
res_sk1_2hpi = []
res_raw_3hpi = []
res_sk1_3hpi = []

# for k in np.linspace(0.8, 1.2, 40):
    # Raw Pi/2
    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW1', 'Zero', 'Detection_Count')
    # durations = ((1,), (1,), (1000,), (1,), (50,), (1,), (MWCarrPi / 2 * k,), (1,), (2000, 1, 1))
    # body = ExportSequenceBody(chapterNames, durations)
    # durations, states, _ = CompileSequence(body)
    # data = np.array(SequencerQuery(durations, states, 1000)[0, 0, :])
    # state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    # res_raw_hpi.append([k, state])
    # print('Raw Pi/2: %.2f %.2f' % (k, state))

    # SK1 Pi/2
    # chapterNames = (
    # 'Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW1', 'MW3', 'MW2', 'Zero', 'Detection_Count')
    # durations = (
    # (1,), (1,), (1000,), (1,), (50,), (1,), (MWCarrPi / 2 * k,), (MWCarrPi * 2 * k,), (MWCarrPi * 2 * k,), (1,),
    # (2000, 1, 1))
    # body = ExportSequenceBody(chapterNames, durations)
    # durations, states, _ = CompileSequence(body)
    # data = np.array(SequencerQuery(durations, states, 1000)[0, 0, :])
    # state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    # res_sk1_hpi.append([k, state])
    # print('SK1 Pi/2: %.2f %.2f' % (k, state))
# res_raw_hpi = np.array(res_raw_hpi)
# res_sk1_hpi = np.array(res_sk1_hpi)
# save({'MWCPHPiFile': {'raw_hpi': res_raw_hpi, 'sk1_hpi': res_sk1_hpi}})

# for k in np.linspace(0.8, 1.2, 40):
#     # Raw Pi
#     chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW1', 'Zero', 'Detection_Count')
#     durations = ((1,), (1,), (1000,), (1,), (50,), (1,), (MWCarrPi * k,), (1,), (2000, 1, 1))
#     body = ExportSequenceBody(chapterNames, durations)
#     durations, states, _ = CompileSequence(body)
#     data = np.array(SequencerQuery(durations, states, 1000)[0, 0, :])
#     state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
#     res_raw_2hpi.append([k, state])
#     print('Raw Pi: %.2f %.2f' % (k, state))
#
#     # SK1 Pi
#     chapterNames = (
#     'Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW1', 'MW3', 'MW2', 'Zero', 'MW1', 'MW3', 'MW2', 'Zero', 'Detection_Count')
#     durations = (
#     (1,), (1,), (1000,), (1,), (50,), (1,), (MWCarrPi / 2 * k,), (MWCarrPi * 2 * k,), (MWCarrPi * 2 * k,), (1,), (MWCarrPi / 2 * k,), (MWCarrPi * 2 * k,), (MWCarrPi * 2 * k,), (1,),
#     (2000, 1, 1))
#     body = ExportSequenceBody(chapterNames, durations)
#     durations, states, _ = CompileSequence(body)
#     data = np.array(SequencerQuery(durations, states, 1000)[0, 0, :])
#     state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
#     res_sk1_2hpi.append([k, state])
#     print('SK1 Pi: %.2f %.2f' % (k, state))
# res_raw_2hpi = np.array(res_raw_2hpi)
# res_sk1_2hpi = np.array(res_sk1_2hpi)
# save({'MWCP2HPiFile': {'raw_2hpi': res_raw_2hpi, 'sk1_2hpi': res_sk1_2hpi}})

for k in np.linspace(0.8, 1.2, 40):
    # Raw 3Pi/2
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW1', 'Zero', 'Detection_Count')
    durations = ((1,), (1,), (1000,), (1,), (50,), (1,), (MWCarrPi * 3 / 2 * k,), (1,), (2000, 1, 1))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    data = np.array(SequencerQuery(durations, states, 1000)[0, 0, :])
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    res_raw_3hpi.append([k, state])
    print('Raw 3Pi/2: %.2f %.2f' % (k, state))

    # SK1 3Pi/2
    chapterNames = (
    'Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW1', 'MW3', 'MW2', 'Zero', 'MW1', 'MW3', 'MW2', 'Zero', 'MW1', 'MW3', 'MW2', 'Zero', 'Detection_Count')
    durations = (
    (1,), (1,), (1000,), (1,), (50,), (1,), (MWCarrPi / 2 * k,), (MWCarrPi * 2 * k,), (MWCarrPi * 2 * k,), (1,), (MWCarrPi / 2 * k,), (MWCarrPi * 2 * k,), (MWCarrPi * 2 * k,), (1,), (MWCarrPi / 2 * k,), (MWCarrPi * 2 * k,), (MWCarrPi * 2 * k,), (1,),
    (2000, 1, 1))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    data = np.array(SequencerQuery(durations, states, 1000)[0, 0, :])
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]
    res_sk1_3hpi.append([k, state])
    print('SK1 3Pi/2: %.2f %.2f' % (k, state))
res_raw_3hpi = np.array(res_raw_3hpi)
res_sk1_3hpi = np.array(res_sk1_3hpi)
save({'MWCP3HPiFile': {'raw_3hpi': res_raw_3hpi, 'sk1_3hpi': res_sk1_3hpi}})

# plt.plot(res_raw_hpi[:, 0], res_raw_hpi[:, 1], '.b', label='Raw')
# plt.plot(res_sk1_hpi[:, 0], res_sk1_hpi[:, 1], '.r', label='SK1')
# plt.title('MW Composite Pulse Pi/2\n%s = %.1f us' % (r'$t_{\pi}$', MWCarrPi))
# plt.plot(res_raw_2hpi[:, 0], res_raw_2hpi[:, 1], '.b', label='Raw')
# plt.plot(res_sk1_2hpi[:, 0], res_sk1_2hpi[:, 1], '.r', label='SK1')
# plt.title('MW Composite Pulse Pi\n%s = %.1f us' % (r'$t_{\pi}$', MWCarrPi))
plt.plot(res_raw_3hpi[:, 0], res_raw_3hpi[:, 1], '.b', label='Raw')
plt.plot(res_sk1_3hpi[:, 0], res_sk1_3hpi[:, 1], '.r', label='SK1')
plt.title('MW Composite Pulse 3Pi/2\n%s = %.1f us' % (r'$t_{\pi}$', MWCarrPi))

plt.xlabel('Time(us)')
plt.ylabel('State')
plt.legend(loc='upper left')
plt.show()
