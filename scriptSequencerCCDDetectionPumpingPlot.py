import socket
import matplotlib.pyplot as plt
from Sequencer import *
from Data import *
from CVIONS import *


cooling_time = 100000


def detection_amp0(repeats=200):
    logging.getLogger('Sequencer').disabled = True

    client = socket.socket()
    client.connect(('192.168.33.2', 10030))
    client.settimeout(None)

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'CCD', 'Zero', 'Zero', 'Cooling')
    durations = ((1,), (1,), (1000,), (1,), (1161,), (2000,), (10000,), (cooling_time,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    print('cmd :MEASure:KINEtics:NUM %d' % repeats)
    client.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
    client.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client.send(b':MEASure:KINEtics:NUM?\n')
        recv = client.recv(1024).decode('utf-8').removesuffix('\n')
        if int(float(recv)) == repeats:
            print('recv :MEASure:KINEtics:NUM %d' % repeats)
            break

    print('cmd :MEASure:KINEtics:RUN ON')
    client.send(b':MEASure:KINEtics:RUN ON\n')
    client.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client.send(b':MEASure:KINEtics:RUN?\n')
        if client.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            print('recv :MEASure:KINEtics:RUN ON')
            break

    while True:
        client.send(b':MEASure:KINEtics:READy?\n')
        if client.recv(1024).decode('utf-8').removesuffix('\n') == '1':
            print('recv :MEASure:KINEtics:READy 1')
            break

    SequencerQuery(durations, states, repeats)

    while True:
        client.send(b':MEASure:KINEtics:RUN?\n')
        if client.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

        time.sleep(0.1)

    client.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
    num = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
    print('recv :SOURce:IMAGe:KINEtics:NUM %d' % num)

    client.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
    width = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
    print('recv :SOURce:IMAGe:KINEtics:WIDTH %d' % width)

    client.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
    height = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
    print('recv :SOURce:IMAGe:KINEtics:HEIGHT %d' % height)

    client.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
    recv = ''

    while True:
        recv += client.recv(1000000).decode('utf-8')
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

    np.save("CCDData\\DetectionAmp0.npy", image)
    np.save("CCDData\\DetectionAmp0_%s.npy" % tnow(), image)

    # plt.figure(figsize=(20, 2))
    # plt.imshow(np.mean(image, 0))
    # plt.tight_layout()
    # plt.axis('off')
    # plt.show()

    client.send(b'\n')
    client.close()


def detection(repeats=200):
    logging.getLogger('Sequencer').disabled = True

    client = socket.socket()
    client.connect(('192.168.33.2', 10030))
    client.settimeout(None)

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (1000,), (1,), (1161,), (2000,), (10000,), (cooling_time,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    print('cmd :MEASure:KINEtics:NUM %d' % repeats)
    client.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
    client.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client.send(b':MEASure:KINEtics:NUM?\n')
        recv = client.recv(1024).decode('utf-8').removesuffix('\n')
        if int(float(recv)) == repeats:
            print('recv :MEASure:KINEtics:NUM %d' % repeats)
            break

    print('cmd :MEASure:KINEtics:RUN ON')
    client.send(b':MEASure:KINEtics:RUN ON\n')
    client.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client.send(b':MEASure:KINEtics:RUN?\n')
        if client.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            print('recv :MEASure:KINEtics:RUN ON')
            break

    while True:
        client.send(b':MEASure:KINEtics:READy?\n')
        if client.recv(1024).decode('utf-8').removesuffix('\n') == '1':
            print('recv :MEASure:KINEtics:READy 1')
            break

    SequencerQuery(durations, states, repeats)

    while True:
        client.send(b':MEASure:KINEtics:RUN?\n')
        if client.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

        time.sleep(0.1)

    client.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
    num = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
    print('recv :SOURce:IMAGe:KINEtics:NUM %d' % num)

    client.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
    width = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
    print('recv :SOURce:IMAGe:KINEtics:WIDTH %d' % width)

    client.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
    height = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
    print('recv :SOURce:IMAGe:KINEtics:HEIGHT %d' % height)

    client.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
    recv = ''

    while True:
        recv += client.recv(1000000).decode('utf-8')
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

    np.save("CCDData\\Detection.npy", image)
    np.save("CCDData\\Detection_%s.npy" % tnow(), image)

    # plt.figure(figsize=(20, 2))
    # plt.imshow(np.mean(image, 0))
    # plt.tight_layout()
    # plt.axis('off')
    # plt.show()

    client.send(b'\n')
    client.close()


def pumping(repeats=200):
    logging.getLogger('Sequencer').disabled = True

    client = socket.socket()
    client.connect(('192.168.33.2', 10030))
    client.settimeout(None)

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (1000,), (1,), (50,), (1,), (1161,), (2000,), (10000,), (cooling_time,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    print('cmd :MEASure:KINEtics:NUM %d' % repeats)
    client.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
    client.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client.send(b':MEASure:KINEtics:NUM?\n')
        recv = client.recv(1024).decode('utf-8').removesuffix('\n')
        if int(float(recv)) == repeats:
            print('recv :MEASure:KINEtics:NUM %d' % repeats)
            break

    print('cmd :MEASure:KINEtics:RUN ON')
    client.send(b':MEASure:KINEtics:RUN ON\n')
    client.recv(1024).decode('utf-8').removesuffix('\n')

    while True:
        client.send(b':MEASure:KINEtics:RUN?\n')
        if client.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
            print('recv :MEASure:KINEtics:RUN ON')
            break

    while True:
        client.send(b':MEASure:KINEtics:READy?\n')
        if client.recv(1024).decode('utf-8').removesuffix('\n') == '1':
            print('recv :MEASure:KINEtics:READy 1')
            break

    SequencerQuery(durations, states, repeats)

    while True:
        client.send(b':MEASure:KINEtics:RUN?\n')
        if client.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
            break

        time.sleep(0.1)

    client.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
    num = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
    print('recv :SOURce:IMAGe:KINEtics:NUM %d' % num)

    client.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
    width = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
    print('recv :SOURce:IMAGe:KINEtics:WIDTH %d' % width)

    client.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
    height = int(client.recv(1024).decode('utf-8').removesuffix('\n'))
    print('recv :SOURce:IMAGe:KINEtics:HEIGHT %d' % height)

    client.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
    recv = ''

    while True:
        recv += client.recv(1000000).decode('utf-8')
        if recv.endswith('\n'):
            break

        time.sleep(0.01)

    image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width)

    np.save("CCDData\\Pumping.npy", image)
    np.save("CCDData\\Pumping_%s.npy" % tnow(), image)

    # plt.figure(figsize=(20, 2))
    # plt.imshow(np.mean(image, 0))
    # plt.tight_layout()
    # plt.axis('off')
    # plt.show()

    client.send(b'\n')
    client.close()


def plot():
    data1 = np.load('CCDData\\Detection.npy').astype(np.float64)
    data0 = np.load('CCDData\\Pumping.npy').astype(np.float64)

    # data1 = data1[:, :, 300:700]
    # data0 = data0[:, :, 300:700]

    for j in range(data1.shape[0]):
        data1[j, :, :] -= background(data1[j, :, :])
        data0[j, :, :] -= background(data0[j, :, :])

    data1_mean = np.mean(data1, 0)
    para_cv = CVIONS_FAST(data1_mean, 1.5, 0.5)
    # print(para_cv)

    save({'PARA_CV': para_cv})

    # plt.imshow(data1_mean)
    # plt.title('Detection')
    # plt.show()
    # exit()
    #
    # data0_mean = np.mean(data0, 0)
    # plt.title('Pumping')
    # plt.imshow(data0_mean)
    # plt.show()
    # exit()

    ion_no = 0
    print(para_cv.shape)

    data0_mean = np.mean(data0, 0)
    r = data1_mean.shape[0]
    c = data1_mean.shape[1]
    data10 = np.zeros((r * 2, c))
    data10[:r, :] = data1_mean
    data10[r:, :] = data0_mean
    plt.imshow(data10)
    axes = plt.gca()

    circle = plt.Circle((para_cv[ion_no, 1], para_cv[ion_no, 2]), np.sqrt(para_cv[ion_no, 3] / np.pi), color='r',
                        fill=False)
    axes.add_artist(circle)

    # for i in range(para_cv.shape[0]):
    #     circle = plt.Circle((para_cv[i, 1], para_cv[i, 2]), np.sqrt(para_cv[i, 3] / np.pi), color='r', fill=False)
    #     axes.add_artist(circle)

    plt.tight_layout()
    plt.axis('off')
    plt.show()

    def threshold_method(enp=True):  # exclude noise pixel

        thr_in_d = [0] * 5
        fid_in_d = [0] * 5
        for d in range(1, 6):
            x = round(para_cv[ion_no, 1])
            y = round(para_cv[ion_no, 2])

            if enp:
                c1 = np.array([0.] * data1.shape[0])
                c0 = np.array([0.] * data0.shape[0])
                cm1 = np.array([data1[i, y - d:y + d + 1, x - d:x + d + 1].ravel() for i in range(data1.shape[0])])
                cm0 = np.array([data0[i, y - d:y + d + 1, x - d:x + d + 1].ravel() for i in range(data0.shape[0])])
                for j in range(cm1.shape[0]):
                    ord1 = np.argsort(cm1[j, :])
                    ord0 = np.argsort(cm0[j, :])
                    s1 = []
                    s0 = []
                    for k in range(-5, -1):
                        s1.append(cm1[j, ord1[k]])
                        s0.append(cm0[j, ord0[k]])
                    c1[j] = np.mean(s1)
                    c0[j] = np.mean(s0)
            else:
                c1 = np.mean(np.mean(data1[:, y - d:y + d + 1, x - d:x + d + 1], 2), 1)
                c0 = np.mean(np.mean(data0[:, y - d:y + d + 1, x - d:x + d + 1], 2), 1)

            # plt.hist(c0, bins=20)
            # plt.hist(c1, bins=20)
            # plt.show()

            thr = [j for j in range(1, 100, 1)]
            res0 = [0.] * len(thr)
            res1 = [0.] * len(thr)
            res2 = [0.] * len(thr)
            for j in range(len(thr)):
                res0[j] = np.count_nonzero(c0 > thr[j]) / len(c0)
                res1[j] = np.count_nonzero(c1 < thr[j]) / len(c1)
                res2[j] = np.max([res0[j], res1[j]])

            fid = np.min(res2)
            thr_list = thr[np.argmin(res2)]
            # plt.plot(thr, res0)
            # plt.plot(thr, res1)
            # plt.show()
            thr_in_d[d - 1] = thr_list
            fid_in_d[d - 1] = fid

        fid_best = fid_in_d[np.argmin(fid_in_d)]
        d_best = np.argmin(fid_in_d) + 1
        thr_best = thr_in_d[np.argmin(fid_in_d)]
        print(fid_best, d_best, thr_best)

    def gauss_1d_method():
        res = []
        vbin = [j for j in range(1, 6)]

        for j in range(len(vbin)):
            x0 = round(para_cv[ion_no, 1])
            y0 = round(para_cv[ion_no, 2])

            data1_1d = np.mean(data1[:, y0 - vbin[j]:y0 + vbin[j] + 1, x0 - 20:x0 + 21], 1)
            data0_1d = np.mean(data0[:, y0 - vbin[j]:y0 + vbin[j] + 1, x0 - 20:x0 + 21], 1)

            data1_1d_mean = np.mean(data1_1d, 0)

            x = np.arange(data1_1d_mean.shape[0])
            y = data1_1d_mean

            amp_t = np.max(y)
            x0_t = np.argmax(y)
            sgm_t = FWHM(x, y) / (2 * np.sqrt(2 * np.log(2)))
            bg_t = np.min(y)
            p0_t = [amp_t, x0_t, sgm_t, bg_t]

            p0, _ = curve_fit(gaussian, x, y, p0_t)
            [amp, x0, sgm, bg] = p0

            # print(p0)
            # x_plot = np.linspace(0, data1_1d_mean.shape[0], 100)
            # y_plot = gaussian(x_plot, *p0)
            # plt.plot(x, y, '.b')
            # plt.plot(x_plot, y_plot, 'r')
            # plt.show()

            amp1 = np.array([0.] * data1_1d.shape[0])
            amp0 = np.array([0.] * data1_1d.shape[0])

            for k in range(data1_1d.shape[0]):
                x = np.arange(data1_1d.shape[1])
                y = data1_1d[k, :]

                p0_t = [(amp + bg) / 2]
                p0, _ = curve_fit(lambda x_, amp_: gaussian(x_, amp_, x0, sgm, bg), x, y, p0_t)
                amp1[k] = p0[0]

                y = data0_1d[k, :]

                p0_t = [(amp + bg) / 2]
                p0, _ = curve_fit(lambda x_, amp_: gaussian(x_, amp_, x0, sgm, bg), x, y, p0_t)
                amp0[k] = p0[0]

                # print(p0)
                # plt.plot(x, y, '.b')
                # x_plot = np.linspace(0, data1_1d_mean.shape[0], 100)
                # y_plot = gaussian(x_plot, *p0, x0, sgm, bg)
                # plt.plot(x_plot, y_plot, 'r')
                # plt.show()

            # plt.hist(amp1, bins=100, color='b')
            # plt.hist(amp0, bins=100, color='g')
            # plt.show()

            thr = [k for k in range(1, 20, 1)]
            e1 = [0.] * len(thr)
            e0 = [0.] * len(thr)
            err = [0.] * len(thr)
            for k in range(len(thr)):
                e1[k] = np.count_nonzero(amp1 <= thr[k]) / len(amp1)
                e0[k] = np.count_nonzero(amp0 > thr[k]) / len(amp0)
                err[k] = np.max([e1[k], e0[k]])

            err_min = np.min(err)
            thr_of_err_min = thr[np.argmin(err)]

            # plt.plot(thr, e1, 'b')
            # plt.plot(thr, e0, 'k')
            # plt.show()

            res.append([vbin[j], err_min, thr_of_err_min])

        res = np.array(res)

        idx = np.argmin(res[:, 1])
        print(res[idx, 1], res[idx, 0], res[idx, 2])

    def gauss_2d_method():
        global data1, data0

        x0 = round(para_cv[ion_no, 1])
        y0 = round(para_cv[ion_no, 2])

        data1 = data1[:, y0 - 10:y0 + 11, x0 - 10:x0 + 11]
        data0 = data0[:, y0 - 10:y0 + 11, x0 - 10:x0 + 11]

        data1_mean = np.mean(data1, 0)

        # plt.imshow(data1_mean)
        # plt.show()

        zm = np.max(data1_mean)
        [ym, xm] = divmod(np.argmax(data1_mean), data1_mean.shape[1])
        rm = 1
        while data1_mean[ym + rm, xm] > zm * 0.3:
            rm += 1

        x = np.arange(xm - rm, xm + rm + 1)
        y = np.arange(ym - rm, ym + rm + 1)
        x, y = np.meshgrid(x, y)
        z = data1_mean[y, x]

        # plt.imshow(z)
        # plt.show()

        amp_t = np.max(z)
        x0_t = xm
        y0_t = ym
        sgmx_t = rm
        sgmy_t = rm
        bg_t = 0
        p0_t = [amp_t, x0_t, y0_t, sgmx_t, sgmy_t, bg_t]
        p0, _ = curve_fit(lambda var, amp, x0, y0, sgmx, sgmy, bg:
                          gaussian_2d(var, amp, x0, y0, sgmx, sgmy, bg).ravel(),
                          (x, y),
                          z.ravel(),
                          p0_t)
        [amp, x0, y0, sgmx, sgmy, bg] = p0

        # print(p0)

        amp1 = np.array([0.] * data1.shape[0])
        amp0 = np.array([0.] * data0.shape[0])

        for k in range(data1.shape[0]):
            z = data1[k, y, x]

            p0_t = [(amp + bg) / 2]
            p0, _ = curve_fit(lambda var, amp_:
                              gaussian_2d(var, amp_, x0, y0, sgmx, sgmy, bg).ravel(),
                              (x, y),
                              z.ravel(),
                              p0_t)
            amp1[k] = p0[0]

            z = data0[k, y, x]

            p0_t = [(amp + bg) / 2]
            p0, _ = curve_fit(lambda var, amp_:
                              gaussian_2d(var, amp_, x0, y0, sgmx, sgmy, bg).ravel(),
                              (x, y),
                              z.ravel(),
                              p0_t)
            amp0[k] = p0[0]

        # plt.hist(amp1, bins=100, color='b')
        # plt.hist(amp0, bins=100, color='g')
        # plt.show()

        thr = [k for k in range(1, 20, 1)]
        e1 = [0.] * len(thr)
        e0 = [0.] * len(thr)
        err = [0.] * len(thr)
        for k in range(len(thr)):
            e1[k] = np.count_nonzero(amp1 <= thr[k]) / len(amp1)
            e0[k] = np.count_nonzero(amp0 > thr[k]) / len(amp0)
            err[k] = np.max([e1[k], e0[k]])

        err_min = np.min(err)
        thr_of_err_min = thr[np.argmin(err)]

        # plt.plot(thr, e1, 'b')
        # plt.plot(thr, e0, 'k')
        # plt.show()

        print(err_min, rm, thr_of_err_min)

    # threshold_method(enp=False)
    threshold_method(enp=True)
    # gauss_1d_method()
    # gauss_2d_method()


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


# detection_amp0(repeats=1000)
detection(repeats=200)
pumping(repeats=200)
plot()
