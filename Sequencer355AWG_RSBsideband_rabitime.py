import math
from scipy.special import genlaguerre
m171=171*1.665e-27
h=6.626e-34
hbar=h/(2*math.pi)
lambda0=355e-9
OmegaMM=2.1#trapfrequency
def generate_duration(times,n,t,Omega0):#times为sideband cooling的次数,n为声子数,omega0为carrier的rabbi rate，t为扫描的变量
    duration=((1,), (1,), (3000,), (1,), (50,), (1,), (1,), (40,))

    for i in range(times):
        # OmegaM = 2 * math.pi * OmegaMM * 1e6
        # eta = 2 * math.pi / lambda0 * math.sqrt(hbar / (2 * m171 * OmegaM * 2))
        eta = 0.1
        # print(eta)
        if(i<n):
        #Raman_time=math.sqrt(n)/math.sqrt(n-i )*60#时间正比于sqrt(n),每次冷却减少一个声子

            Omega=Omega0*math.exp(-eta**2/2)*math.sqrt(1/(n-i))*eta*genlaguerre(n-i-1,1)(eta**2)
            Raman_time = 1 / 2 / Omega
            # print(Raman_time)
            duration = duration + ((Raman_time,), (1,), (10,), (1,), (Raman_time,), (1,), (10,), (1,))
        else:
            Omega = Omega0 * math.exp(-eta ** 2 / 2) * math.sqrt(1 / 1) * eta * genlaguerre(0, 1)(eta ** 2)
            Raman_time = 1 / 2 / Omega
            # print(Raman_time)
            duration = duration + ((Raman_time,), (1,), (5,), (1,), (Raman_time,), (1,), (5,), (1,))
        #Raman_time=0.1*exp(-0.1**2/2)


    duration=duration+((73,), (1,), (t,), (1,), (2000, 1, 1))
    return duration
if __name__ == '__main__':
    duration=generate_duration(60, 10, 5, 1/24)
    print(duration)