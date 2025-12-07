import os
os.chdir('..')

import matplotlib.pyplot as plt
from scipy import interpolate
from Data import *
from Fit import *


amp_file_frq_center = 130.


data = load()
AOM369AmpFile = data['AOM369FrqFile']
frq = AOM369AmpFile[:, 0]
vol = AOM369AmpFile[:, 1]
frq_vol_ratio = vol / vol[np.argwhere(frq == amp_file_frq_center)[0, 0]]

frq = frq[10:61]
frq_vol_ratio = frq_vol_ratio[10:61]

AOM369AmpFile = data['AOM369AmpFile']
amp = AOM369AmpFile[:, 0]
vol = AOM369AmpFile[:, 1]

vol_target = np.max(vol) * 0.9 * np.min(frq_vol_ratio)

frq_target_vol = vol_target / frq_vol_ratio

inter_f = interpolate.interp1d(vol, amp, kind='linear')
frq_target_amp = np.round(inter_f(frq_target_vol), 3)

save({'AOM369CalibrateFrqAmpFunc': np.array([frq, frq_target_amp]).transpose()})

plt.plot(frq, frq_target_amp, '.b')
plt.xlabel('Frq(MHz)')
plt.ylabel('Amp')
plt.title('AOM 369 Calibrate DDS Frq Amp\nVol(=Power) = %.3f' % vol_target)
plt.show()
