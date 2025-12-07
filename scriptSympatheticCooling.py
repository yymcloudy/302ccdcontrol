import socket
import time
import numpy as np
import matplotlib.pyplot as plt
from Sequencer import *
from CVIONS import *


def set_dds369(ch, frq=None, amp=None):
    client = socket.socket()
    client.connect(('192.168.33.3', 10015))
    client.settimeout(0.5)

    if frq:
        client.send(b':SOURce:%d:FREQuency %.7f\n' % (ch, frq))
        client.recv(1024).decode('utf-8').removesuffix('\n')
        while True:
            client.send(b':SOURce:%d:FREQuency?\n' % ch)
            recv = client.recv(1024).decode('utf-8').removesuffix('\n')
            if abs(float(recv) - frq) < 1e-7:
                break
            time.sleep(0.1)

    if amp:
        client.send(b':SOURce:%d:AMPLitude %.3f\n' % (ch, amp))
        client.recv(1024).decode('utf-8').removesuffix('\n')
        while True:
            client.send(b':SOURce:%d:AMPLitude?\n' % ch)
            recv = client.recv(1024).decode('utf-8').removesuffix('\n')
            if abs(float(recv) - amp) < 1e-4:
                break
            time.sleep(0.1)

    client.send(b'\n')
    client.close()


def get_cooling_image():
    print('Get Cooling Image')

    client_ccd.send(b':STATus:LOOP:SINGlescan ON\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':STATus:LOOP:SINGlescan?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            break
        time.sleep(0.05)

    client_ccd.send(b':SOURce:IMAGe:SINGlescan:WIDTH?\n')
    width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))
    client_ccd.send(b':SOURce:IMAGe:SINGlescan:HEIGHT?\n')
    height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    repeats = 50
    data = np.zeros((repeats, height, width))

    for i in range(repeats):
        client_ccd.send(b':SOURce:IMAGe:SINGlescan:DATA?\n')
        recv = ''
        while True:
            recv += client_ccd.recv(100000).decode('utf-8')
            if recv.endswith('\n'):
                break
            time.sleep(0.01)
        image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(height, width)

        data[i, :, :] = image

    client_ccd.send(b':STATus:LOOP:SINGlescan OFF\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':STATus:LOOP:SINGlescan?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

    np.save(fpath + 'Cooling.npy', data)


def get_cooling_detection():
    print('Get Cooling Detection')

    chapterNames = ('Zero', 'Zero', 'Cooling', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    repeats = 200

    client_ccd.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:NUM?\n')
        recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
        if int(float(recv)) == repeats:
            break

    client_ccd.send(b':MEASure:KINEtics:RUN ON\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            break

    while True:
        client_ccd.send(b':MEASure:KINEtics:READy?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == '1':
            break

    SequencerQuery(durations, states, repeats)

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

        time.sleep(0.1)

    client_ccd.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
    num = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
    width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
    height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
    recv = ''

    while True:
        recv += client_ccd.recv(1000000).decode('utf-8')
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

    np.save(fpath + 'CoolingDetection.npy', image)


def get_cooling_pumping_detection():
    print('Get Cooling Pumping Detection')

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Pumping', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (50,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    repeats = 200

    client_ccd.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:NUM?\n')
        recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
        if int(float(recv)) == repeats:
            break

    client_ccd.send(b':MEASure:KINEtics:RUN ON\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            break

    while True:
        client_ccd.send(b':MEASure:KINEtics:READy?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == '1':
            break

    SequencerQuery(durations, states, repeats)

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

        time.sleep(0.1)

    client_ccd.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
    num = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
    width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
    height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
    recv = ''

    while True:
        recv += client_ccd.recv(1000000).decode('utf-8')
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

    np.save(fpath + 'CoolingPumpingDetection.npy', image)


def get_cooling_delay_detection():
    print('Get Cooling Delay Detection')

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (delay,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    repeats = 200

    client_ccd.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:NUM?\n')
        recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
        if int(float(recv)) == repeats:
            break

    client_ccd.send(b':MEASure:KINEtics:RUN ON\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            break

    while True:
        client_ccd.send(b':MEASure:KINEtics:READy?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == '1':
            break

    SequencerQuery(durations, states, repeats)

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

        time.sleep(0.1)

    client_ccd.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
    num = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
    width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
    height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
    recv = ''

    while True:
        recv += client_ccd.recv(1000000).decode('utf-8')
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

    np.save(fpath + 'Delay%dms#CoolingDelayDetection.npy' % (delay * 1e-3), image)


def get_cooling_image_2():
    print('Get Cooling Image')

    client_ccd.send(b':STATus:LOOP:SINGlescan ON\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':STATus:LOOP:SINGlescan?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            break
        time.sleep(0.05)

    client_ccd.send(b':SOURce:IMAGe:SINGlescan:WIDTH?\n')
    width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))
    client_ccd.send(b':SOURce:IMAGe:SINGlescan:HEIGHT?\n')
    height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    repeats = 50
    data = np.zeros((repeats, height, width))

    for i in range(repeats):
        client_ccd.send(b':SOURce:IMAGe:SINGlescan:DATA?\n')
        recv = ''
        while True:
            recv += client_ccd.recv(100000).decode('utf-8')
            if recv.endswith('\n'):
                break
            time.sleep(0.01)
        image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(height, width)

        data[i, :, :] = image

    client_ccd.send(b':STATus:LOOP:SINGlescan OFF\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':STATus:LOOP:SINGlescan?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

    np.save(fpath + describe + '#Cooling.npy', data)


def get_cooling_sc():
    print('Get Cooling SC')

    chapterNames = ('Zero', 'Zero', 'Cooling', 'CCD', 'SC_EOM147On', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    repeats = 200

    client_ccd.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:NUM?\n')
        recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
        if int(float(recv)) == repeats:
            break

    client_ccd.send(b':MEASure:KINEtics:RUN ON\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            break

    while True:
        client_ccd.send(b':MEASure:KINEtics:READy?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == '1':
            break

    SequencerQuery(durations, states, repeats)

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

        time.sleep(0.1)

    client_ccd.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
    num = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
    width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
    height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
    recv = ''

    while True:
        recv += client_ccd.recv(1000000).decode('utf-8')
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

    np.save(fpath + describe + '#CoolingSC.npy', image)


def get_cooling_sc_detection():
    print('Get Cooling SC Detection')

    chapterNames = ('Zero', 'Zero', 'Cooling', 'ShutterOff', 'SC_EOM147On_ShutterOff', 'ShutterOn', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (10000,), (delay,), (10000,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    repeats = 200

    client_ccd.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:NUM?\n')
        recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
        if int(float(recv)) == repeats:
            break

    client_ccd.send(b':MEASure:KINEtics:RUN ON\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            break

    while True:
        client_ccd.send(b':MEASure:KINEtics:READy?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == '1':
            break

    SequencerQuery(durations, states, repeats)

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

        time.sleep(0.1)

    client_ccd.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
    num = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
    width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
    height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
    recv = ''

    while True:
        recv += client_ccd.recv(1000000).decode('utf-8')
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

    np.save(fpath + describe + '#CoolingSCDetection.npy', image)


def get_cooling_pumping_sc_detection():
    print('Get Cooling Pumping SC Detection')

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Pumping', 'ShutterOff', 'SC_EOM147On_ShutterOff', 'ShutterOn', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (50,), (10000,), (delay,), (10000,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    repeats = 200

    client_ccd.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:NUM?\n')
        recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
        if int(float(recv)) == repeats:
            break

    client_ccd.send(b':MEASure:KINEtics:RUN ON\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            break

    while True:
        client_ccd.send(b':MEASure:KINEtics:READy?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == '1':
            break

    SequencerQuery(durations, states, repeats)

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

        time.sleep(0.1)

    client_ccd.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
    num = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
    width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
    height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
    recv = ''

    while True:
        recv += client_ccd.recv(1000000).decode('utf-8')
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

    np.save(fpath + describe + '#CoolingPumpingSCDetection.npy', image)


def get_cooling_delay_sc_detection():
    print('Get Cooling Delay SC Detection')

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'ShutterOff', 'SC_EOM147On_ShutterOff', 'ShutterOn', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (delay0,), (10000,), (delay,), (10000,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    repeats = 200

    client_ccd.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:NUM?\n')
        recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
        if int(float(recv)) == repeats:
            break

    client_ccd.send(b':MEASure:KINEtics:RUN ON\n')
    client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            break

    while True:
        client_ccd.send(b':MEASure:KINEtics:READy?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == '1':
            break

    SequencerQuery(durations, states, repeats)

    while True:
        client_ccd.send(b':MEASure:KINEtics:RUN?\n')
        if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

        time.sleep(0.1)

    client_ccd.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
    num = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
    width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
    height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

    client_ccd.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
    recv = ''

    while True:
        recv += client_ccd.recv(1000000).decode('utf-8')
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

    np.save(fpath + describe + '#CoolingDelaySCDetection.npy', image)


def plot_cooling_delay_detection():
    image = np.mean(np.load(fpath + 'Delay%dms#CoolingDelayDetection.npy' % (delay * 1e-3)), 0)
    image -= background(image)
    plt.imshow(image)
    plt.show()


def plot_cooling_sc_detection():
    image = np.mean(np.load(fpath + describe + '#CoolingSCDetection.npy'), 0)
    image -= background(image)
    plt.imshow(image)
    plt.show()


fpath = 'D:\\S302-CryoTrapExperiment\\Scripts\\Result\\20220510-4\\'


describe = 'PosCenterAmp25Frq248Delay400'

pos = 'Center'

client_ccd = socket.socket()
client_ccd.connect(('192.168.33.2', 10030))
client_ccd.settimeout(0.5)


get_cooling_image()
get_cooling_detection()
get_cooling_pumping_detection()

for frq in (248,):
    for amp in (0.4,):
        print('Set DDS %d %.2f' % (frq, amp))
        set_dds369(3, frq, amp)
        time.sleep(2)
        describe = 'Pos%sAmp%dFrq%d' % (pos, amp * 100., frq)
        get_cooling_image_2()
        get_cooling_sc()

        for delay in range(100000, 100000 + 1, 100000):
            get_cooling_delay_detection()
            describe = 'Pos%sAmp%dFrq%dDelay%d' % (pos, amp * 100., frq, delay * 1e-3)
            get_cooling_pumping_sc_detection()
            get_cooling_sc_detection()

client_ccd.send(b'\n')
client_ccd.close()

# plot_cooling_delay_detection()
# plot_cooling_sc_detection()
