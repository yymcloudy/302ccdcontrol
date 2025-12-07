import numpy as np
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt
def fit_func(t,A,B,T,omega):
    y=A+B*np.exp(-t/T)*np.cos(omega*t)
    return y

data=np.load("NPY\co_pro_singlerabi_qubit_Coherent2022-11-11-18-35-23.npy",allow_pickle=True)
xdata=data[:,0]
ydata=data[:,1]
popt,pcov=curve_fit(fit_func,xdata,ydata,p0=[0.5,0.5,100000,1/10000],absolute_sigma=True)
print(popt)
xplot=np.linspace(xdata[0],xdata[-1],100)
plt.plot(xplot, fit_func(xplot, *popt), 'r-',label='fit' )
plt.scatter(xdata, ydata, label='data')
plt.xlabel("time/us")
plt.ylabel("counts")
plt.title("ramsey_fit,   T="+str(popt[2]/1000)+"ms")
singlerabi_Detuning = popt[3]/2/np.pi
print(singlerabi_Detuning)
print(popt[3])
plt.legend()
plt.show()
