import socket
import matplotlib.pyplot as plt
from Sequencer import *
from Data import *

logging.getLogger('Sequencer').disabled = True

client_ccd = socket.socket()
client_ccd.connect(('192.168.32.200', 10030))
client_ccd.settimeout(None)

client_rs240m = socket.socket()
client_rs240m.connect(('192.168.33.3', 10018))
client_rs240m.settimeout(0.5)
MWCarr = data['MWCarr']
MWCarrPi = data['MWCarrPi']

chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'MW', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
durations = ((1,), (1,), (1000,), (1,), (50,), (1,), (MWCarrPi/2,), (1,), (615,), (2000,), (4438,), (50000,))
ExportSequenceFile('Sequence\\CCDMW.seq', chapterNames, durations, exporthead=False)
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

repeats = 100

print('cmd :MEASure:KINEtics:NUM %d' % repeats)
client_ccd.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ccd.send(b':MEASure:KINEtics:NUM?\n')
    recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
    if int(float(recv)) == repeats:
        print('recv :MEASure:KINEtics:NUM %d' % repeats)
        break

print('cmd :MEASure:KINEtics:RUN ON')
client_ccd.send(b':MEASure:KINEtics:RUN ON\n')
client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ccd.send(b':MEASure:KINEtics:RUN?\n')
    if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
        print('recv :MEASure:KINEtics:RUN ON')
        break

while True:
    client_ccd.send(b':MEASure:KINEtics:READy?\n')
    if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == '1':
        print('recv :MEASure:KINEtics:READy 1')
        break

SequencerQuery(durations, states, repeats)

while True:
    client_ccd.send(b':MEASure:KINEtics:RUN?\n')
    if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
        break

    time.sleep(0.1)

client_ccd.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
num = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))
print('recv :SOURce:IMAGe:KINEtics:NUM %d' % num)

client_ccd.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))
print('recv :SOURce:IMAGe:KINEtics:WIDTH %d' % width)

client_ccd.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))
print('recv :SOURce:IMAGe:KINEtics:HEIGHT %d' % height)

client_ccd.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
recv = ''

while True:
    recv += client_ccd.recv(1000000).decode('utf-8')
    if recv.endswith('\n'):
        break

    time.sleep(0.01)

image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

np.save("CCDData\\MWHPi.npy", image)
np.save("CCDData\\MWHPi_%s.npy" % tnow(), image)

client_ccd.send(b'\n')
client_ccd.close()
