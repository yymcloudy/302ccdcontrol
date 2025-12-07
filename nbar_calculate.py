import numpy as np
import time
import matplotlib.pyplot as plt

n_b = 0.6
n_r = 0.08
k = n_r/n_b
n = 1/(1/k - 1)
print(n)

# time
x = [0, 1000, 2000, 3000, 4000]
# phonon
y = [0.1, 0.22, 0.31, 0.53, 0.47]
coeff = np.polyfit(x, y, 1)
print(coeff)


