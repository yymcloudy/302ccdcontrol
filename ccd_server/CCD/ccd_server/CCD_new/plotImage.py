import matplotlib.pyplot as plt
import numpy as np

from CVIONS import background

image = np.load('image.npy')[:, :, :].astype(np.float64)

# for j in range(image.shape[0]):
#     image[j, :, :] -= background(image[j, :, :])

# image = np.load('Pumping.npy')[:, 100:140, :]
plt.figure()
plt.imshow(np.mean(image, 0))
plt.figure()
plt.plot(np.mean(np.mean(image, 0), 1))
plt.figure()
plt.plot(np.mean(np.mean(image, 0), 0))
# for i in range(1, 6):
#     plt.subplot(1, 5, i)
#     plt.plot(np.mean(np.mean(image, 0)[:, 200 * (i - 1): 200 * i - 1], 1))
# plt.hist(image.flatten(), bins=1000)
plt.show()
