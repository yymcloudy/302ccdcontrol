import math
import base64
import io
from matplotlib import cm
import cv2
from PIL import Image
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter, gaussian_laplace
from skimage.measure import label
from Fit import *


def background(image):
    sgm_est = 30
    hist, bin_edges = np.histogram(image.ravel(), bins=int(np.ptp(image) / (sgm_est / 10)))
    bin_mid = (bin_edges[:-1] + bin_edges[1:]) / 2

    [x, y] = [bin_mid, hist]

    amp_t = np.max(y)
    x0_t = bin_edges[np.argmax(y)]
    sgm_t = FWHM(x, y) / (2 * np.sqrt(2 * np.log(2)))
    bg_t = np.min(y)
    p0_t = [amp_t, x0_t, sgm_t, bg_t]

    p0, _ = curve_fit(gaussian, x, y, p0_t)
    [amp, x0, sgm, bg] = p0

    idx = np.where(abs(x - x0) < sgm * 2)
    y1 = y[idx]
    x1 = x[idx]

    p1_t = p0
    p1, _ = curve_fit(gaussian, x1, y1, p1_t)
    [amp, x0, sgm, bg] = p0

    return x0


def CVIONS(image, gf_sigma=1, threshold=0.3):

    def fit_one_ion(image):
        zm = np.max(image)
        [ym, xm] = divmod(np.argmax(image), image.shape[1])
        rm = 1
        while image[ym + rm, xm] > zm * threshold:
            rm += 1
        pm = [zm, xm, ym, rm]
        x = np.arange(xm - rm, xm + rm + 1)
        y = np.arange(ym - rm, ym + rm + 1)
        x, y = np.meshgrid(x, y)
        z = image[y, x]

        amp_t = np.max(z)
        x0_t = xm
        y0_t = ym
        sgmx_t = rm
        sgmy_t = rm
        p0_t = [amp_t, x0_t, y0_t, sgmx_t, sgmy_t]
        p0, _ = curve_fit(lambda var, amp, x0, y0, sgmx, sgmy:
                          gaussian_2d(var, amp, x0, y0, sgmx, sgmy, 0).ravel(),
                          (x, y),
                          z.ravel(),
                          p0_t)

        return pm, p0

    def cut_the_ion(image, p0):
        [xc, yc, sgmx, sgmy] = p0[1:5]
        x = np.arange(int(xc - sgmx * 4), math.ceil(xc + sgmx * 4))
        y = np.arange(int(yc - sgmy * 4), math.ceil(yc + sgmy * 4))
        x, y = np.meshgrid(x, y)

        image[y, x] -= gaussian_2d((x, y), *p0, 0)

    def fit_all_ions(image, para_fit0):
        para_fit1 = np.zeros((para_fit0.shape[0], para_fit0.shape[1] + 1))

        if para_fit0.shape[0] > 1:
            x0_mid = [round(i) for i in (para_fit0[:-1, 1] + para_fit0[1:, 1]) / 2]

        for i in range(para_fit0.shape[0]):
            p0_t = para_fit0[i, :]
            [x0_t, y0_t, sgmx_t, sgmy_t] = p0_t[1:]

            if para_fit0.shape[0] > 1:
                x1 = np.max([round(2 * x0_t - x0_mid[i]) if i == 0 else x0_mid[i-1],
                             int(x0_t - sgmx_t * 2)])
                x2 = np.min([round(2 * x0_t - x0_mid[i - 1]) if i == para_fit0.shape[0] - 1 else x0_mid[i],
                             math.ceil(x0_t + sgmx_t * 2)])
            else:
                x1 = int(x0_t - sgmx_t * 2)
                x2 = math.ceil(x0_t + sgmx_t * 2)

            x = np.arange(x1, x2 + 1)
            y = np.arange(int(y0_t - sgmy_t * 2), math.ceil(y0_t + sgmy_t * 2) + 1)

            x, y = np.meshgrid(x, y)
            z = image[y, x]

            bg_t = 0
            p0, _ = curve_fit(lambda var, amp, x0, y0, sgmx, sgmy, bg:
                              gaussian_2d(var, amp, x0, y0, sgmx, sgmy, bg).ravel(),
                              (x, y),
                              z.ravel(),
                              [*p0_t, bg_t])
            para_fit1[i, :] = p0

        return para_fit1

    bg = background(image)
    image = image - bg

    image_gf = gaussian_filter(image, sigma=gf_sigma)

    para_max = np.array([[]])
    para_fit0 = np.array([[]])

    while True:
        # fit one ion
        pm, p0 = fit_one_ion(image_gf)

        if para_fit0.size == 0:
            para_max = np.array([pm])
            para_fit0 = np.array([p0])
        else:
            i = np.searchsorted(para_fit0[:, 1], p0[1])
            para_max = np.insert(para_max, i, pm, axis=0)
            para_fit0 = np.insert(para_fit0, i, p0, axis=0)

        # cut the ion
        cut_the_ion(image_gf, p0)

        # check ions left
        zm = np.max(image_gf)
        [ym, xm] = divmod(np.argmax(image_gf), image.shape[1])
        if para_fit0.shape[0] == 1:
            ratio = zm / para_fit0[0, 0]
        else:
            i = np.searchsorted((para_fit0[:-1, 1] + para_fit0[1:, 1]) / 2, xm)
            ratio = zm / para_fit0[i, 0]

        if ratio < 0.5:
            break

    # fit again with raw data
    para_fit1 = fit_all_ions(image, para_fit0)

    # figure, axes = plt.subplots()
    # for p0 in para_fit1:
    #     e = Ellipse(xy=(p0[1], p0[2]), width=p0[3] * 3, height=p0[4] * 3, color='r', fill=False)
    #     axes.add_artist(e)
    # plt.title('Circle')
    # plt.imshow(image)
    # plt.show()
    return para_fit1


def CVIONS_FAST(image, LoG_sigma=1.5, threshold=0.3):
    # bg = background(image)
    # image = image - bg

    image_log = gaussian_laplace(image, LoG_sigma)

    image_log = 1 - (image_log - np.min(image_log)) / (np.max(image_log) - np.min(image_log))

    image_bn = np.where(image_log > threshold, 1, 0)

    image_lb = label(image_bn)

    lb_num = np.max(image_lb)

    para_num = 4
    para_cv = np.zeros((lb_num, para_num))

    for lb in range(1, lb_num + 1):
        count = image[image_lb == lb]
        wgt = count / np.sum(count)
        y, x = np.where(image_lb == lb)

        max_count = np.max(count)
        x0 = np.average(x, weights=wgt)
        y0 = np.average(y, weights=wgt)
        s = np.count_nonzero(image_lb == lb)

        para_cv[lb - 1, :] = [max_count, x0, y0, s]

    order = np.argsort(para_cv[:, 1])

    for i in range(para_num):
        para_cv[:, i] = para_cv[order, i]

    # figure, axes = plt.subplots()
    # for i in range(para_cv.shape[0]):
    #     circle = plt.Circle((para_cv[i, 1], para_cv[i, 2]), np.sqrt(para_cv[i, 3] / np.pi), color='r', fill=False)
    #     axes.add_artist(circle)
    # plt.title('Circle')
    # plt.imshow(image)
    # plt.pause(1)
    # plt.close()
    return para_cv


def cal_pos_proj(pos, plt_enable=False):
    x = pos[:, 0]
    y = pos[:, 1]

    p = np.polyfit(x, y, 1)
    theta = np.arctan(p[0])
    rot_mat = [[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]]
    pos_proj = np.dot(pos, rot_mat)

    if plt_enable:
        plt.figure()
        plt.plot(x, y, '.b')
        plt.plot(pos_proj[:, 0], pos_proj[:, 1] * 0 + np.mean(pos[:, 1]), '.r')

    return pos_proj[:, 0]


def fill_dark_ions(z):
    if len(z) < 3:
        return z

    gap = np.diff(z)
    i_min_gap = np.argmin(gap)
    min_gap = gap[i_min_gap]

    n_dark_ions = np.zeros(len(gap)).astype(int)
    adj_gap = min_gap
    for i in range(i_min_gap - 1, -1, -1):
        gap_ratio = gap[i] / adj_gap
        if gap_ratio > 1.5:
            n_dark_ions[i] = round(gap_ratio) - 1
            adj_gap = gap[i] / round(gap_ratio)
        else:
            adj_gap = gap[i]
    adj_gap = min_gap
    for i in range(i_min_gap + 1, len(gap), 1):
        gap_ratio = gap[i] / adj_gap
        if gap_ratio > 1.5:
            n_dark_ions[i] = round(gap_ratio) - 1
            adj_gap = gap[i] / round(gap_ratio)
        else:
            adj_gap = gap[i]

    z_fill = z
    z_fill_BorD = np.ones(len(z)).astype(int)
    for i in range(len(n_dark_ions)):
        if n_dark_ions[i] > 0:
            z_fill = np.insert(z_fill, i+1, np.linspace(z[i], z[i+1], n_dark_ions[i] + 2)[1:-1])
            z_fill_BorD = np.insert(z_fill_BorD, i+1, np.zeros(n_dark_ions[i]))

    return z_fill, z_fill_BorD


def encode_pic(image, para_cv=None):
    image = (image - np.min(image)) / (np.max(image) - np.min(image))
    pic = np.delete(np.uint8(cm.gray(image) * 255), 3, 2)

    if para_cv is not None:
        for i in range(para_cv.shape[0]):
            x = round(para_cv[i, 1])
            y = round(para_cv[i, 2])
            pic[y-1:y+2, x-1:x+2, 0] = 0
            pic[y-1:y+2, x-1:x+2, 1] = 0
            pic[y-1:y+2, x-1:x+2, 2] = 255

    ret, buf = cv2.imencode('.jpg', pic)
    return base64.b64encode(Image.fromarray(np.uint8(buf)).tobytes()).decode('utf-8')


def decode_pic(image_str):
    img = Image.open(io.BytesIO(base64.b64decode(image_str.encode('utf-8'))))
    image = np.array(img.getdata()).reshape(img.size[1], img.size[0], 3)
    img.show()
    return image