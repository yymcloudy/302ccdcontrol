import numpy as np
from datetime import datetime


def tnow():
    return datetime.now().strftime('%Y%m%d%H%M%S')


def load():
    return np.load('E:\\Gangxi\\20220818py-script\\Data\\data.npy', allow_pickle=True)[()]


def save(var_new):
    var_old = load()
    np.save('Data\\data_%s.npy' % tnow(), var_old)
    for key in var_new:
        var_old[key] = var_new[key]
    np.save('Data\\data.npy', var_old)


data = load()
