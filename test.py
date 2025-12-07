import numpy as np
import time
import matplotlib.pyplot as plt
from scipy.io import loadmat, savemat

phase = 1
print(np.array(phase))

x = np.load('E:\\Gangxi\\20220818py-script\\experience_data\\20ions.12.15data2023-12-18-16-30-03.npy')
print(x)
y = loadmat('E:\\Gangxi\\20220818py-script\\Plot\\N20_spectrum.mat')
print(y.keys())

dz = [5.61869041,4.7360505,4.71038862,4.59963054,4.49969894,3.87663279,4.87419764,3.57075909,4.79412651,3.91754365,4.84877944,3.64904608,
      5.20167095,4.04254667,5.27634941,4.68234666,4.92523208,4.78871791,5.70685747]

# 计算平均值
average_value = sum(dz) / len(dz)

print("平均值:", average_value)
