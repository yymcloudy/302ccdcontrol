# -*- coding: utf-8 -*-
"""
Created on Fri Dec 25 13:58:32 2020

@author: QingHua
"""
import numpy as np
from scipy.optimize import minimize

# freq in kHz
omega = 2*np.pi*np.array([2684,2701,2716,2730,2742,2754,2763,2772,2779,2783])
omega = np.sort(omega)
# distance in um
symmetric = True
dz = np.array([6.9, 6, 5.55, 5.1, 5.4])

def dist2localfreq(dz, omx):
    # input ion spacing dz in um and trap freq omx in kHz
    # output local freq omega_i and coupling t_ij
    z = np.insert(np.cumsum(dz), 0, 0)
    L = z.size
    rinv3 = np.abs(z.reshape(1, -1) - z.reshape(-1, 1))
    rinv3[range(L), range(L)] = 1
    rinv3 = 1 / rinv3**3
    rinv3[range(L), range(L)] = 0
    coef = 9e9 * 1.602e-19**2 / 171 / 1.66e-27 / 1e-6**3 / 1e3**2
    
    omega = np.sqrt(omx**2 - coef * np.sum(rinv3, axis=1))
    t_ij = coef / 2 / np.sqrt(omega[:, np.newaxis] * omega[np.newaxis, :]) \
            * rinv3
    omega = omega - 0.5 / omx * np.sum(t_ij**2, axis=1)
    t_ij = t_ij - 0.5 / omx * np.dot(t_ij, t_ij.T)
    t_ij[range(L), range(L)] = 0
    return(omega, t_ij)

def dist2collectivefreq(dz, omx):
    omega_i, t_ij = dist2localfreq(dz, omx)
    V = t_ij + np.diag(omega_i)
    Evals = np.linalg.eigvalsh(V)
    return(Evals)

def dist2collectivefreq2(dz, omx):
    z = np.insert(np.cumsum(dz), 0, 0)
    L = z.size
    rinv3 = np.abs(z.reshape(1, -1) - z.reshape(-1, 1))
    rinv3[range(L), range(L)] = 1
    rinv3 = 1 / rinv3**3
    rinv3[range(L), range(L)] = 0
    coef = 9e9 * 1.602e-19**2 / 171 / 1.66e-27 / 1e-6**3 / 1e3**2
    V = coef * rinv3
    V[range(L), range(L)] = -np.sum(V, axis=1) + omx**2
    Evals = np.sqrt(np.linalg.eigvalsh(V))
    return(Evals)

def symmetric_dz(L, dz, symmetric=True):
    if symmetric:
        if L % 2 == 0:
            dz = np.concatenate((dz, dz[::-1][1:]))
        else:
            dz = np.concatenate((dz, dz[::-1]))
    assert L == dz.size + 1
    return(dz)

def fun(dz, omega_k):
    Evals = dist2collectivefreq(dz, np.max(omega_k))
    dif = np.sum((Evals - omega_k)**2)
    fun.counter += 1
    if fun.counter % 100 == 0:
        print(dz, dif)
    return(dif)

fun.counter = 0
myfun = lambda x : fun(symmetric_dz(omega.size, x, symmetric), omega)
res = minimize(myfun, dz, method='BFGS')
dz = symmetric_dz(omega.size, res.x, symmetric)
omega_fit = dist2collectivefreq(dz, np.max(omega))