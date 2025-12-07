import socket
from Sequencer import *
from Data import *
from CVIONS import *
from Sequencer355AWGcount_equal_difference_sideband_rabitime import *

logging.getLogger('Sequencer').disabled = True

client_ccd = socket.socket()
client_ccd.connect(('192.168.32.200', 10030))
client_ccd.settimeout(None)

def get_image():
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

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width).astype(
        np.float64)
    for i in range(image.shape[0]):
        image[i, :, :] -= background(image[i, :, :])

    return image

chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
durations = ((1,), (1,), (5000,), (1,), (615,), (2000,), (4438,), (1,))
body = ExportSequenceBody(chapterNames, durations)
durations, states, _ = CompileSequence(body)
image = get_image()
np.save("CCDData\\355CarrierRabiScanTime_Detection.npy", image)

chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (615,), (2000,), (4438,), (1,))
body = ExportSequenceBody(chapterNames, durations)
durations, states, _ = CompileSequence(body)
image = get_image()
np.save("CCDData\\355CarrierRabiScanTime_Pumping.npy", image)

for t in np.arange(0.1, 301, 10):

    # chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
    #                ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
    #                ('Zero', 'Pumping', 'Zero', '210M_AOM', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    # durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
    #             generate_duration(10, 20, 50, 10) * 3 + \
    #             ((1,), (4.5,), (1,), (t,), (1,), (615,), (2000,), (4438,), (1,))

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'AWG1', 'Zero') + \
                   ('SBC', 'Zero', 'Pumping', 'Zero', 'SBC', 'Zero', 'Pumping', 'Zero',) * 50 * 3 + \
                   ('Zero', '210M_AOM', 'Zero', '210M_AOM', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (5000,), (1,), (50,), (1,), (1,), (19.5,),) + \
                generate_duration(10, 20, 50, 10) * 3 + \
                ((1,), (4.5,), (1,), (t,), (1,), (615,), (2000,), (4438,), (1,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    image = get_image()
    np.save("CCDData\\355CarrierRabiScanTime_%.1f_CR.npy" % t, image)

    print('%.1f Finish' % t)


client_ccd.send(b'\n')
client_ccd.close()
