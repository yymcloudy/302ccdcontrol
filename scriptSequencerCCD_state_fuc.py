import matplotlib.pyplot as plt
import numpy as np
from CVIONS import *
from Data import *
from scriptSequencerCCDDetection_calposfuc import *

data1 = np.load('CCDData\\MWScanTime_30.1_Detection.npy').astype(np.float64)
data0 = np.load('CCDData\\MWScanTime_30.1_Pumping.npy').astype(np.float64)

para_th = para_thre(data1,data0)
print(para_th)
datac = np.load('CCDData\\MWScanTime_30.1_MW.npy').astype(np.float64)
def state(datac, ion_no, para_th):
    x = round(para_th[ion_no, 0])
    y = round(para_th[ion_no, 1])
    d = round(para_th[ion_no, 3])
    thre = round(para_th[ion_no, 2])
    cc = np.array([0.] * datac.shape[0])
    cm1 = np.array([datac[i, y - d:y + d + 1, x - d:x + d + 1].ravel() for i in range(datac.shape[0])])
    # 按照data1的repeat进行分组
    for j in range(cm1.shape[0]):
        ord1 = np.argsort(cm1[j, :])
        # 将每个分组里面的(2d+1)^2的离子数据集合进行升序列排列，输出值为index
        s1 = []
        for k in range(-5, -1):
            # 选取数值次最大的四个数据，去掉了最大数据
            s1.append(cm1[j, ord1[k]])
        cc[j] = np.mean(s1)

    state_c = np.count_nonzero(cc > thre) / len(cc)
    print(state_c)
    return state_c

state(datac, 0, para_th)

