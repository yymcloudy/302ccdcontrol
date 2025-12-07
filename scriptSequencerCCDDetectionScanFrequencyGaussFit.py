import socket
import matplotlib.pyplot as plt
from Sequencer import *
from Data import *
from CVIONS import *

logging.getLogger('Sequencer').disabled = True

client_ccd = socket.socket()
client_ccd.connect(('192.168.32.200', 10030))
client_ccd.settimeout(None)

client_dds369 = socket.socket()
client_dds369.connect(('192.168.33.3', 10015))
client_dds369.settimeout(0.5)

_, body = ImportSequenceFile('Sequence\\CCDDetection.seq')
durations, states, _ = CompileSequence(body)

client_dds369.send(b':SOURce:2:FREQuency?\n')
frqi = float(client_dds369.recv(1024).decode('utf-8').removesuffix('\n'))

res = []

for frq in range(110, 151, 2):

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


    def gauss_1d_fit():
        vbin = 5

        x0 = round(para_cv[0, 1])
        y0 = round(para_cv[0, 2])

        image_mean = np.mean(image[y0 - vbin:y0 + vbin + 1, x0 - 40:x0 + 41], 0)

        x = np.arange(image_mean.shape[0])
        y = image_mean

        amp_t = np.max(y)
        x0_t = np.argmax(y)
        sgm_t = FWHM(x, y) / (2 * np.sqrt(2 * np.log(2)))
        bg_t = np.min(y)
        p0_t = [amp_t, x0_t, sgm_t, bg_t]

        p0, _ = curve_fit(gaussian, x, y, p0_t)
        [amp, x0, sgm, bg] = p0

        return p0

        # print(p0)
        # x_plot = np.linspace(0, image_mean.shape[0], 1000)
        # y_plot = gaussian(x_plot, *p0)
        # plt.plot(x, y, '.b')
        # plt.plot(x_plot, y_plot, 'r')
        # plt.title('AMP=%.1f,  SGM=%.1f,  BG=%.1f' % (amp, sgm, bg))
        # plt.ion()
        # plt.pause(0.1)
        # plt.ioff()

    client_dds369.send(b':SOURce:2:FREQuency %.7f\n' % frq)
    client_dds369.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client_dds369.send(b':SOURce:2:FREQuency?\n')
        recv = client_dds369.recv(1024).decode('utf-8').removesuffix('\n')
        if abs(float(recv) - frq) < 1e-7:
            break

    time.sleep(0.1)

    image = get_image()
    para_cv = CVIONS_FAST(image, threshold=0.5)

    [amp, x0, sgm, bg] = gauss_1d_fit()

    res.append([frq, amp, x0, sgm, bg])
    print('%.3f %.2f %.2f %.2f %.2f' % (frq, amp, x0, sgm, bg))

print('cmd :SOURce:2:FREQuency %.7f' % frqi)
client_dds369.send(b':SOURce:2:FREQuency %.7f\n' % frqi)
client_dds369.recv(1024).decode('utf-8').removesuffix('\n')

while True:
    client_dds369.send(b':SOURce:2:FREQuency?\n')
    recv = float(client_dds369.recv(1024).decode('utf-8').removesuffix('\n'))
    if abs(recv - frqi) < 1e-7:
        print('recv :SOURce:2:FREQuency %.7f' % recv)
        break

client_ccd.send(b'\n')
client_ccd.close()

res = np.array(res)
save({'DETTFrqCCDFile': res})

x = res[:, 0]
y = res[:, 1]
plt.plot(x, y, '.b')
plt.xlabel('Frequency(MHz)')
plt.ylabel('Gauss 1D Amplitude')
plt.title('Detection Scan Frequency')
plt.show()
