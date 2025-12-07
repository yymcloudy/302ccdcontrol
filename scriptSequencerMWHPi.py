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

chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW', 'Zero', 'Detection_Count')
durations = ((1,), (1,), (1000,), (1,), (50,), (1,), (MWCarrPi/2,), (1,), (2000, 1, 1))
# ExportSequenceFile('Sequence\\MW.seq', chapterNames, durations, exporthead=False)
body = ExportSequenceBody(chapterNames, durations)
durations, states, _ = CompileSequence(body)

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
plt.figure(figID)
while True:
    if not plt.fignum_exists(figID):
        break

    data = SequencerQuery(durations, states, 200)[0, 0, :]
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]

    plt.clf()
    plt.hist(data)
    plt.xlabel('Counts')
    plt.ylabel('Times')
    plt.title('%.2f  %.2f' % (np.mean(data), state * 100.), fontdict={'fontsize': 50})
    plt.ion()
    plt.pause(0.1)
    plt.ioff()
