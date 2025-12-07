import matplotlib.pyplot as plt
from Sequencer import *
import socket
from Data import *

logging.getLogger('Sequencer').disabled = True

# def set(self, profile, channel, frequency=None, amplitude=None, phase=None, update=True):
#     if profile in range(self.profile_num) and channel in range(self.channel_num):
#         if frequency is not None and 0 <= frequency <= 1000:
#             self.data[profile][channel][0] = frequency
#         if amplitude is not None and 0 <= amplitude <= 1:
#             self.data[profile][channel][1] = amplitude
#         if phase is not None and 0 <= phase <= 360:
#             self.data[profile][channel][2] = phase
#
#     if update:
#         self.update()

client_rs240m = socket.socket()
client_rs240m.connect(('192.168.33.3', 10018))
client_rs240m.settimeout(0.5)

client_rs240m.send(b':SOURce:FREQuency?\n')
frqrs = float(client_rs240m.recv(1024).decode('utf-8').removesuffix('\n')) / 1e6

client_ddsRaman = socket.socket()
client_ddsRaman.connect(('192.168.33.3', 10016))
client_ddsRaman.settimeout(0.5)

# _, body = ImportSequenceFile('Sequence\\Detection.seq')
# durations, states, _ = CompileSequence(body)

client_ddsRaman.send(b':SOURce:2:PROfile:0:FREQuency?\n')
frqi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))
client_ddsRaman.send(b':SOURce:2:PROfile:0:AMPLitude?\n')
ampi = float(client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n'))

print(frqi)
print(ampi)

#
# frq = frqrs + 35.744
# client_ddsRaman.send(b':SOURce:2:FREQuency %.7f\n' % frq)
# client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
#
# while True:
#     client_ddsRaman.send(b':SOURce:2:FREQuency?\n')
#     recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
#     # print(recv)
#     if abs(float(recv) - frq) < 1e-7:
#         break
#
# time.sleep(0.1)

# frq0 = 236.245
frq0 = 240.020
# frq0 = 240.250
# frq0 = 240.015962 - 35.7380
# frq0 = 241.882
# frq0 = 241.189
client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency %.7f\n' % frq0)
client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency?\n')
    recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
    print(recv)
    if abs(float(recv) - frq0) < 1e-7:
        break

time.sleep(0.1)

amp = 1.0
client_ddsRaman.send(b':SOURce:0:PROfile:0:AMPLitude %.3f\n' % amp)
client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ddsRaman.send(b':SOURce:0:PROfile:0:AMPLitude?\n')
    recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
    # print(recv)
    if abs(float(recv) - amp) < 1e-4:
        break

client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency?\n')
recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
print(recv)

client_ddsRaman.send(b':SOURce:0:PROfile:0:AMPLitude?\n')
recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
print(recv)




frq1 = 130.00
client_ddsRaman.send(b':SOURce:1:PROfile:0:FREQuency %.7f\n' % frq0)
client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ddsRaman.send(b':SOURce:1:PROfile:0:FREQuency?\n')
    recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
    print(recv)
    if abs(float(recv) - frq0) < 1e-7:
        break

time.sleep(0.1)

amp = 1.0
client_ddsRaman.send(b':SOURce:1:PROfile:0:AMPLitude %.3f\n' % amp)
client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ddsRaman.send(b':SOURce:1:PROfile:0:AMPLitude?\n')
    recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
    # print(recv)
    if abs(float(recv) - amp) < 1e-4:
        break

client_ddsRaman.send(b':SOURce:0:PROfile:0:FREQuency?\n')
recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
print(recv)

client_ddsRaman.send(b':SOURce:0:PROfile:0:AMPLitude?\n')
recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
print(recv)





# DDSRaman240M--DDS3PRO0
# frq = frqrs
frq = 237.366
client_ddsRaman.send(b':SOURce:2:PROfile:0:FREQuency %.7f\n' % frq)
client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ddsRaman.send(b':SOURce:2:PROfile:0:FREQuency?\n')
    recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
    # print(recv)
    if abs(float(recv) - frq) < 1e-7:
        break

time.sleep(0.1)

amp = 1.0
client_ddsRaman.send(b':SOURce:2:PROfile:0:AMPLitude %.3f\n' % amp)
client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ddsRaman.send(b':SOURce:2:PROfile:0:AMPLitude?\n')
    recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
    # print(recv)
    if abs(float(recv) - amp) < 1e-4:
        break

client_ddsRaman.send(b':SOURce:2:PROfile:0:FREQuency?\n')
recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
print(recv)

client_ddsRaman.send(b':SOURce:2:PROfile:0:AMPLitude?\n')
recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
print(recv)

# DDSRaman240M--DDS3PRO1
frq = 237.639
client_ddsRaman.send(b':SOURce:2:PROfile:1:FREQuency %.7f\n' % frq)
client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ddsRaman.send(b':SOURce:2:PROfile:1:FREQuency?\n')
    recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
    # print(recv)
    if abs(float(recv) - frq) < 1e-7:
        break

time.sleep(0.1)

amp = 1.0
client_ddsRaman.send(b':SOURce:2:PROfile:1:AMPLitude %.3f\n' % amp)
client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ddsRaman.send(b':SOURce:2:PROfile:1:AMPLitude?\n')
    recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
    # print(recv)
    if abs(float(recv) - amp) < 1e-4:
        break

client_ddsRaman.send(b':SOURce:2:PROfile:1:FREQuency?\n')
recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
print(recv)

client_ddsRaman.send(b':SOURce:2:PROfile:1:AMPLitude?\n')
recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
print(recv)

# frq3 = 240.015884 - 35.7440
frq3 = 100
# frq3 = 242.365
# frq3 = 242.381
client_ddsRaman.send(b':SOURce:3:PROfile:0:FREQuency %.7f\n' % frq3)
client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ddsRaman.send(b':SOURce:3:PROfile:0:FREQuency?\n')
    recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
    # print(recv)
    if abs(float(recv) - frq3) < 1e-7:
        break

time.sleep(0.1)

amp = 1.0
client_ddsRaman.send(b':SOURce:3:PROfile:0:AMPLitude %.3f\n' % amp)
client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_ddsRaman.send(b':SOURce:3:PROfile:0:AMPLitude?\n')
    recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
    # print(recv)
    if abs(float(recv) - amp) < 1e-4:
        break

client_ddsRaman.send(b':SOURce:3:PROfile:0:FREQuency?\n')
recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
print(recv)

client_ddsRaman.send(b':SOURce:3:PROfile:0:AMPLitude?\n')
recv = client_ddsRaman.recv(1024).decode('utf-8').removesuffix('\n')
print(recv)

