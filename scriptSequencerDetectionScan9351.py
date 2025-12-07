import matplotlib.pyplot as plt
from Sequencer import *
import socket
import time
from Data import *


class ClientLaserLock:

    def __init__(self):
        self.client = socket.socket()
        self.client.connect(('192.168.33.3', 10008))
        self.client.settimeout(0.5)

        self.wave_init = {'L369': 0, 'L399': 0, 'L935': 0, 'L9351': 0}
        self.get_init_wave()

    def close(self):
        self.set_init_wave()

        self.client.send(b'Bye')
        self.client.close()

    def get_init_wave(self):
        for laser in self.wave_init.keys():
            self.client.send((':SOURce:LOCK:REFErence:%s?\n' % laser).encode('utf-8'))
            self.wave_init[laser] = float(self.client.recv(1024).decode('utf-8').removesuffix('\n'))

    def set_init_wave(self):
        for laser in self.wave_init.keys():
            self.client.send((':SOURce:LOCK:REFErence:%s %f\n' % (laser, self.wave_init[laser])).encode('utf-8'))
            self.client.recv(1024)

    def set_wave(self, laser, wave):
        self.client.send((':SOURce:LOCK:REFErence:%s %f\n' % (laser, wave)).encode('utf-8'))
        self.client.recv(1024)
        time.sleep(0.1)


class ClientSequencer:

    def __init__(self):
        logging.getLogger('Sequencer').disabled = True

    def get_detection(self):
        _, body = ImportSequenceFile('Sequence\\Detection.seq')
        durations, states, _ = CompileSequence(body)
        data = np.array(SequencerQuery(durations, states, 200)[0, 0, :])
        return np.mean(data)


clientlaserlock = ClientLaserLock()
clientsequencer = ClientSequencer()

laser = 'L9351'
wave_center = 935.180100
wave_span = 0.0001
wave_step = 0.000005

res = []
for wave in np.arange(wave_center - wave_span / 2, wave_center + wave_span / 2 + 1e-5, wave_step):
    clientlaserlock.set_wave(laser, wave)
    time.sleep(1)
    count = clientsequencer.get_detection()
    print(wave, count)
    res.append([wave, count])

clientlaserlock.close()

res = np.array(res)
