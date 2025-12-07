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
MWCarrPi = data['MWCarrPi']

chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW1', 'Zero', 'Detection_Count')
durations = ((1,), (1,), (1000,), (1,), (50,), (1,), (MWCarrPi,), (1,), (2000, 1, 1))
body1 = ExportSequenceBody(chapterNames, durations)
durations1, states1, _ = CompileSequence(body1)

chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW1', 'Zero', 'Detection_Count')
durations = ((1,), (1,), (1000,), (1,), (50,), (1,), (0.01,), (1,), (2000, 1, 1))
body0 = ExportSequenceBody(chapterNames, durations)
durations0, states0, _ = CompileSequence(body0)

print('cmd :SOURce:FREQuency %.6f' % MWCarr)
client_rs240m.send(b':SOURce:FREQuency %.6f\n' % (MWCarr * 1e6))
client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_rs240m.send(b':SOURce:FREQuency?\n')
    recv = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6
    if abs(recv - MWCarr) < 1e-6:
        print('recv :SOURce:FREQuency %.6f' % recv)
        break

figID = 1
plt.figure(figID, figsize=(15, 10))
while True:
    if not plt.fignum_exists(figID):
        break

    data1 = np.array(SequencerQuery(durations1, states1, 100)[0, 0, :])
    state1 = np.count_nonzero(data1 > 1) * 1.0 / data1.shape[0]

    data0 = np.array(SequencerQuery(durations0, states0, 100)[0, 0, :])
    state0 = np.count_nonzero(data0 > 1) * 1.0 / data0.shape[0]

    plt.clf()
    plt.subplot(1, 2, 1)
    plt.hist(data1)
    plt.xlabel('Counts')
    plt.ylabel('Times')
    plt.title('%.2f  %.2f' % (np.mean(data1), state1 * 100.), fontdict={'fontsize': 50})
    plt.subplot(1, 2, 2)
    plt.hist(data0)
    plt.xlabel('Counts')
    plt.ylabel('Times')
    plt.title('%.2f  %.2f' % (np.mean(data0), state0 * 100.), fontdict={'fontsize': 50})
    plt.ion()
    plt.pause(0.1)
    plt.ioff()
