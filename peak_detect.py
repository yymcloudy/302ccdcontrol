import numpy as np
import matplotlib.pyplot as plt
import scipy.signal
from detecta import detect_peaks

x=np.load("E:\\Gangxi\\20220818py-script\\NPY\\355_AWGspectrum2023-07-01-11-17-01.npy")
#peaks = scipy.signal.find_peaks_cwt(x[:,1], 4)#小波变换寻峰

#plt.plot(x[:,1])
#plt.plot(peaks, x[peaks], "o")
plt.title("Raman Eigenfrequency Spectrum")
#plt.show()
#peaks, _ = scipy.signal.find_peaks(x[:,1],distance=500)
#peaks, _ = scipy.signal.find_peaks(x[:,1],distance=100,height=0.3)
peaks, _ = scipy.signal.find_peaks(x[:,1],prominence=0.15)
print(x[peaks,0])
plt.plot(x[:,0],x[:,1])
plt.plot(x[peaks,0],x[peaks,1],"o")
for i in range(len(peaks)):
    plt.text(x[peaks[i],0],x[peaks[i],1]+0.02,format(x[peaks[i],0],'.3f'))
#plt.text(240,0.6,str(x[peaks,0]))
plt.xlabel("f/MHz")
plt.ylabel("state")
plt.show()
