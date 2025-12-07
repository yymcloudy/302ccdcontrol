import matplotlib.pyplot as plt
from Sequencer import *
import socket
from Data import *

logging.getLogger('Sequencer').disabled = True

client_dds369 = socket.socket()
client_dds369.connect(('192.168.33.3', 10015))
client_dds369.settimeout(0.5)

_, body = ImportSequenceFile('Sequence\\Detection.seq')
durations, states, _ = CompileSequence(body)

client_dds369.send(b':SOURce:2:FREQuency?\n')
frqi = float(client_dds369.recv(1024).decode('utf-8').removesuffix('\n'))

res = []

for frq in range(110, 151, 2):
    client_dds369.send(b':SOURce:2:FREQuency %.7f\n' % frq)
    client_dds369.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_dds369.send(b':SOURce:2:FREQuency?\n')
        recv = client_dds369.recv(1024).decode('utf-8').removesuffix('\n')
        if abs(float(recv) - frq) < 1e-7:
            break
    time.sleep(0.1)

    data = np.array(SequencerQuery(durations, states, 200)[0, 0, :])
    res.append([frq, np.mean(data)])
    print('%.3f %.2f' % (frq, np.mean(data)))

print('cmd :SOURce:2:FREQuency %.7f' % frqi)
client_dds369.send(b':SOURce:2:FREQuency %.7f\n' % frqi)
client_dds369.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_dds369.send(b':SOURce:2:FREQuency?\n')
    recv = float(client_dds369.recv(1024).decode('utf-8').removesuffix('\n'))
    if abs(recv - frqi) < 1e-7:
        print('recv :SOURce:2:FREQuency %.7f' % recv)
        break

res = np.array(res)



save({'DETTFrqFile': res})

x = res[:, 0]
y = res[:, 1]
plt.plot(x, y, '.b')
plt.xlabel('Frequency(MHz)')
plt.ylabel('Mean Counts')
plt.title('Detection Scan Frequency')
plt.show()
