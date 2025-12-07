import matplotlib.pyplot as plt
from atmcd import *
import logging


logging.basicConfig(level=logging.DEBUG)

camera = AndorAtmcd()

# print(camera.get_QE(369.5))

# TemperatureSetPoint
name = "TemperatureSetPoint"
camera.set_setting(name, -68)

camera.set_setting("CoolerMode", 1)

repeats = 100

camera.set_setting("ReadMode", ReadMode.IMAGE)
# camera.set_setting("Binning", microscope.Binning(2, 2))
# camera.set_setting("Roi", microscope.ROI(1, 246, 512, 20))
camera._set_image()
camera.set_setting("BaselineClamp", True)
camera.set_setting("AcquisitionMode", AcquisitionMode.KINETICS)
camera.set_setting("FrameTransferMode", 0)
camera.set_setting("ExposureTime", 0.002)
camera.set_setting("NumberAccumulations", 1)
camera.set_setting("AccumulationCycleTime", 0)
# camera.set_setting("NumberKinectics", repeats)
camera.set_setting("KineticCycleTime", 0)
camera.set_setting("TriggerMode", TriggerMode.EXTERNAL)
camera.set_setting("PreAmpGain", 1)
camera.set_setting("EMAdvanced", 1)
camera.set_setting("gain", 1000)
camera.set_setting("readout mode", 1)
camera.set_setting("VSAmplitude", 0)
camera.set_setting("VSSpeed", 1)

camera.set_setting("FastExtTrigger", 0)
t1 = camera.get_setting("KeepCleanTime")
camera.set_setting("FastExtTrigger", 2)
t2 = camera.get_setting("KeepCleanTime")
print("Purge: %f", t2 - t1)

camera.set_setting("FastExtTrigger", 0)
print(camera.get_setting("KeepCleanTime"))
camera.set_setting("FastExtTrigger", 1)
print(camera.get_setting("KeepCleanTime"))
camera.set_setting("FastExtTrigger", 2)
print(camera.get_setting("KeepCleanTime"))
print(camera.get_setting("ExposureTime"))
print(camera.get_setting("ReadOutTime"))
print(camera.get_setting("AccumulationCycleTime"))
print(camera.get_setting("KineticCycleTime"))
# for key, value in camera._settings.items():
#     print(key, value.describe())

print('start', camera.image["KINETICS"]["TIME"])
camera.kinetics_once(kin_num=repeats)
print('end', camera.image["KINETICS"]["TIME"])
image = np.array([int(i) for i in camera.image["KINETICS"]["DATA"].split(',')]).reshape(camera.image["KINETICS"]["NUM"], camera.image["KINETICS"]["HEIGHT"], camera.image["KINETICS"]["WIDTH"])
np.save('image.npy', image)
