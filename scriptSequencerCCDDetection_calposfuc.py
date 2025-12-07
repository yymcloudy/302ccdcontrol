import matplotlib.pyplot as plt
import numpy as np
from CVIONS import *
from Data import *


#image.shape (repeat, height, width)
# data1 = np.load('CCDData\\Detection_20221202210325.npy').astype(np.float64)
# data0 = np.load('CCDData\\Pumping.npy').astype(np.float64)

def para_thre(data1,data0):
    for j in range(data1.shape[0]):
        data1[j, :, :] -= background(data1[j, :, :])
        data0[j, :, :] -= background(data0[j, :, :])

    data1_mean = np.mean(data1, 0)
    para_cv = CVIONS_FAST(data1_mean, 1.5, 0.4)
    # print(para_cv)

    save({'PARA_CV': para_cv})
    # plt.imshow(data1_mean)
    # plt.title('Detection')
    # plt.show()
    # exit()

    # data0_mean = np.mean(data0, 0)
    # plt.title('Pumping')
    # plt.imshow(data0_mean)
    # plt.show()
    # exit()
    data0_mean = np.mean(data0, 0)
    r = data1_mean.shape[0]
    c = data1_mean.shape[1]
    data10 = np.zeros((r * 2, c))
    data10[:r, :] = data1_mean
    data10[r:, :] = data0_mean

    # plt.clf()
    # 清楚figure中的data保留figure格式
    plt.figure(figsize=(20, 2))
    plt.imshow(data10)
    plt.title('%d' % np.max(data10))
    plt.tight_layout()
    # 自动调整figure格式
    plt.axis('off')
    # print(para_cv.shape)
    # print(para_cv)
    # para_cv = [ion_number, ion_info]  ion_info = [count, x_position, y_position, radius_para]
    # k, b = np.polyfit(para_cv[:, 1], para_cv[:, 2], 1)
    # plt.plot(np.arange(1000), np.arange(1000) * k + b)
    # plt.title(k)
    axes = plt.gca()
    for i in range(para_cv.shape[0]):
        circle = plt.Circle((0 + para_cv[i, 1], para_cv[i, 2]), np.sqrt(para_cv[i, 3] / np.pi), color='r',
                            fill=False)
        axes.add_artist(circle)
    # 根据 para_cv给出图像中离子位置
    plt.title('%d ions, len %d pxs' % (para_cv.shape[0], round(para_cv[-1, 1] - para_cv[0, 1])))

    plt.ion()
    plt.pause(1)
    plt.ioff()

    ion_number = para_cv.shape[0]

    def threshold_method(enp=True):  # exclude noise pixel
        threshold_para = np.zeros([ion_number, 5])
        for ion_no in range(ion_number):
            thr_in_d = [0] * 5
            fid_in_d = [0] * 5
            for d in range(1, 6):
                x = round(para_cv[ion_no, 1])
                y = round(para_cv[ion_no, 2])

                if enp:
                    c1 = np.array([0.] * data1.shape[0])
                    c0 = np.array([0.] * data0.shape[0])
                    cm1 = np.array([data1[i, y - d:y + d + 1, x - d:x + d + 1].ravel() for i in range(data1.shape[0])])
                    # 按照data1的repeat进行分组
                    cm0 = np.array([data0[i, y - d:y + d + 1, x - d:x + d + 1].ravel() for i in range(data0.shape[0])])
                    for j in range(cm1.shape[0]):
                        ord1 = np.argsort(cm1[j, :])
                        #将每个分组里面的(2d+1)^2的离子数据集合进行升序列排列，输出值为index
                        ord0 = np.argsort(cm0[j, :])
                        s1 = []
                        s0 = []
                        for k in range(-5, -1):
                            # 选取数值次最大的四个数据，去掉了最大数据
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
                    # 统计矩阵中分零的个数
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
            # print(fid_best, d_best, thr_best)
            threshold_para[ion_no, 0] = round(para_cv[ion_no, 1])
            threshold_para[ion_no, 1] = round(para_cv[ion_no, 2])
            threshold_para[ion_no, 2] = thr_best
            threshold_para[ion_no, 3] = d_best
            threshold_para[ion_no, 4] = fid_best
        # print(threshold_para)
        return threshold_para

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
    return  threshold_method(enp=True)
    # gauss_1d_method()
    # gauss_2d_method()

# a = para_thre(data1,data0)
# print(a)