import os

from CCD import tnow

os.add_dll_directory('C:\\Program Files\\Andor SDK')

import threading
from datetime import datetime
from microscope.cameras.atmcd import *

_logger = logging.getLogger(__name__)

# supplement Trigger Mode
ATMCD_MODE_TO_TRIGGER[TriggerMode.INTERNAL] = (
    microscope.TriggerType.RISING_EDGE,
    microscope.TriggerMode.ONCE,
)

# fix bug on iXon Ultra 888
microscope.cameras.atmcd.GetCameraInformation = lambda *args: 7
GetNumberPreAmpGains = lambda: 2

# define extra dllFunc
dllFunc('GetCurrentPreAmpGain', [OUTPUT(c_int), OUTSTRING, OUTSTRLEN], ['index', 'name', 'length'])


class ImageNumError(microscope.DeviceError):
    """Raised when figure of GetTotalNumberImagesAcquired() is unexpected.

    """

    pass


class AndorAtmcd(AndorAtmcd):
    def __init__(self, index=0, **kwargs):
        super(AndorAtmcd, self).__init__(index=index, **kwargs)

        self.image = {
            "SINGLE_SCAN": {
                "DATA": ','.join(['%d' % i for i in np.zeros([900, 60]).ravel().tolist()]),
                "WIDTH": 900,
                "HEIGHT": 60,
                "TIME": ""
            },
            "KINETICS": {
                "DATA": ','.join(['%d' % i for i in np.zeros([200, 900, 60]).ravel().tolist()]),
                "NUM": 200,
                "WIDTH": 900,
                "HEIGHT": 60,
                "TIME": ""
            }
        }

        self.ccd_thread = {
            "SINGLE_SCAN_LOOP": {
                "THREAD": threading.Thread(),
                "RUN": False
            },
            "KINETIC_ONCE": {
                "THREAD": threading.Thread(),
                "RUN": False,
                "READY": False,
                "NUM": 200
            }
        }

    """ override class method """

    def initialize(self):
        super(AndorAtmcd, self).initialize()

        # ReadMode
        name = "ReadMode"
        self.add_setting(name, "enum", None, self._bind(SetReadMode), ReadMode)
        if self._caps.ulReadModes & AC_READMODE_FULLIMAGE:
            self.set_setting(name, ReadMode.IMAGE)

        # Binning
        name = "Binning"
        self.add_setting(name, "tuple", self._get_binning, self._set_binning, None)
        self.set_setting(name, microscope.Binning(1, 1))

        # Roi
        name = "Roi"
        self.add_setting(name, "tuple", self._get_roi, self._set_roi, None)
        self.set_setting(name, microscope.ROI(0, 0, 0, 0))

        self._set_image()

        # BaselineClamp
        name = "BaselineClamp"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_BASELINECLAMP:
            self.set_setting(name, True)

        # AcquisitionMode
        name = "AcquisitionMode"
        self.add_setting(name, "enum", None, self._bind(SetAcquisitionMode), AcquisitionMode)
        if self._caps.ulAcqModes & AC_ACQMODE_SINGLE:
            self.set_setting(name, AcquisitionMode.SINGLE)

        # FrameTransferMode
        name = "FrameTransferMode"
        self.add_setting(name, "int", None, self._bind(SetFrameTransferMode), lambda: [(0, "OFF"), (1, "ON")])
        if self._caps.ulAcqModes & AC_ACQMODE_FRAMETRANSFER:
            self.set_setting(name, 0)

        # ExposureTime
        name = "ExposureTime"
        self.add_setting(name, "float", self.get_exposure_time, self._bind(SetExposureTime), (None, None))
        self.set_setting(name, 0.03)

        # NumberAccumulations
        name = "NumberAccumulations"
        self.add_setting(name, "int", None, self._bind(SetNumberAccumulations), (None, None))
        self.set_setting(name, 1)

        # AccumulationCycleTime
        name = "AccumulationCycleTime"
        self.add_setting(name, "float", self.get_accumulate_time, self._bind(SetAccumulationCycleTime), (None, None))
        self.set_setting(name, 0)

        # NumberKinetics
        name = "NumberKinectics"
        self.add_setting(name, "int", None, self._bind(SetNumberKinetics), (None, None))
        self.set_setting(name, 200)

        # KineticCycleTime
        name = "KineticCycleTime"
        self.add_setting(name, "float", self.get_kinetic_time, self._bind(SetKineticCycleTime), (None, None))
        self.set_setting(name, 0.1)

        # TriggerMode
        name = "TriggerMode"
        if self._caps.ulTriggerModes & AC_TRIGGERMODE_INTERNAL:
            self.set_setting(name, TriggerMode.INTERNAL)

        # FastExtTrigger
        name = "FastExtTrigger"
        self.add_setting(name, "int", None, SetFastExtTrigger, lambda: [(0, "Normal"), (1, "Fast"), (2, "Purge")])
        self.set_setting(name, 0)

        # VSAmplitude
        name = "VSAmplitude"
        getter, setter, vrange = None, None, None
        if self._caps.ulSetFunctions & AC_SETFUNCTION_VSAMPLITUDE:
            setter = self._bind(SetVSAmplitude)
        vrange = lambda: [(i, self._bind(GetVSAmplitudeString)(i))
                          for i in range(self._bind(GetNumberVSAmplitudes)())]
        if setter:
            self.add_setting(name, "int", getter, setter, vrange)
            self.set_setting(name, 2)

        # VSSpeed, unit is us
        name = "VSSpeed"
        getter, setter, vrange = None, None, None
        if self._caps.ulSetFunctions & AC_SETFUNCTION_VREADOUT:
            setter = self._bind(SetVSSpeed)
        vrange = lambda: [(i, self._bind(GetVSSpeed)(i))
                          for i in range(self._bind(GetNumberVSSpeeds)())]
        if setter:
            self.add_setting(name, "int", getter, setter, vrange)
            self.set_setting(name, 0)

        # ReadOutMode
        name = "readout mode"
        if self._readout_modes:
            self.set_setting(name, 0)

        # PreAmpGain
        name = "PreAmpGain"
        getter, setter, vrange = None, None, None
        getter = self._bind(microscope.cameras.atmcd.GetCurrentPreAmpGain)
        if self._caps.ulSetFunctions & AC_SETFUNCTION_PREAMPGAIN:
            setter = self._bind(SetPreAmpGain)
        vrange = lambda: [(i, self._bind(GetPreAmpGainText)(i))
                          for i in range(self._bind(GetNumberPreAmpGains)())]
        if setter:
            self.add_setting(name, "int", getter, setter, vrange)
            self.set_setting(name, 1)

        # EMAdvanced
        name = "EMAdvanced"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_EMADVANCED:
            self.add_setting(
                name,
                "int",
                self._bind(GetEMAdvanced),
                self._bind(SetEMAdvanced),
                lambda: [(0, "Disable"), (1, "Enable")]
            )
            self.set_setting(name, 0)

        # Gain
        name = "gain"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_EMCCDGAIN:
            self.set_setting(name, 300)

        # ReadOutTime
        name = "ReadOutTime"
        self.add_setting(name, "float", self._bind(GetReadOutTime), None, (None, None))

        # KeepCleanTime
        name = "KeepCleanTime"
        self.add_setting(name, "float", self._bind(GetKeepCleanTime), None, (None, None))

        # Shutter
        name = "Shutter"
        self.add_setting(name, "enum", None, self._set_shutter, ("ON", "OFF"))
        self.set_setting(name, "OFF")

        # TemperatureSetPoint
        name = "TemperatureSetPoint"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_TEMPERATURE:
            self.set_setting(name, -68)

        # Cooler Enabled
        name = "Cooler Enabled"
        self.set_setting(name, True)

        # CoolerMode
        name = "CoolerMode"
        self.add_setting(name, "int", None, self._set_cooler_mode, lambda: [(0, "Ambient"), (1, "Maintained")])
        self.set_setting(name, 1)

        # FanMode
        name = "Fan mode"
        self.set_setting(name, 0)

        # self.print_version_info()

        self.status = 'ON'

    def _do_shutdown(self) -> None:
        # Stop Loop
        self.status = 'TURN OFF'

        time.sleep(0.1)

        # Shutter
        name = "Shutter"
        self.set_setting(name, "OFF")

        if self.get_setting("CoolerMode") == 1:
            _logger.info("Temperature is maintained on ShutDown...")

            t = self.get_setting("Temperature")
            _logger.info("Temperature is %dC: shutting down camera." % t)

            with self:
                ShutDown()

        else:
            super(AndorAtmcd, self)._do_shutdown()

        # FINISH
        self.status = 'OFF'

    def _get_sensor_temperature(self):
        """Return the sensor temperature."""
        with self:
            return GetTemperatureF()[1]

    """ my own class method """

    def ccd_thread_is_alive(self):
        return True in [value["THREAD"].is_alive() for key, value in self.ccd_thread.items()]

    def kill_ccd_thread(self):
        print(tnow(), 'kill start 1')
        for key, value in self.ccd_thread.items():
            value["RUN"] = False
        print(tnow(), 'kill start 2 ', self._acquiring)
        if self._acquiring:
            self.abort()
        print(tnow(), 'kill start 3')
        while self.ccd_thread_is_alive():
            print(tnow(), 'kill start 3 loop')
            time.sleep(0.1)
        print(tnow(), 'kill start 4')

    def start_acquisition(self):
        with self:
            StartAcquisition()

    def single_scan_loop(self) -> None:
        # _logger.debug("Single Scan Loop ...")

        # try:
        if self._acquiring:
            self.abort()

        # ReadMode
        name = "ReadMode"
        if self._caps.ulReadModes & AC_READMODE_FULLIMAGE:
            self.set_setting("ReadMode", ReadMode.IMAGE)

        # Binning
        name = "Binning"
        self.set_setting(name, microscope.Binning(1, 1))

        # Roi
        name = "Roi"
        # self.set_setting(name, microscope.ROI(1, 482, 1024, 60))
        self.set_setting(name, microscope.ROI(100, 482, 900, 60))

        self._set_image()

        # BaselineClamp
        name = "BaselineClamp"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_BASELINECLAMP:
            self.set_setting(name, True)

        # AcquisitionMode
        name = "AcquisitionMode"
        if self._caps.ulAcqModes & AC_ACQMODE_SINGLE:
            self.set_setting(name, AcquisitionMode.SINGLE)

        # FrameTransferMode
        name = "FrameTransferMode"
        if self._caps.ulAcqModes & AC_ACQMODE_FRAMETRANSFER:
            self.set_setting(name, 0)

        # ExposureTime
        name = "ExposureTime"
        self.set_setting(name, 0.03)

        # NumberAccumulations
        name = "NumberAccumulations"
        self.set_setting(name, 1)

        # AccumulationCycleTime
        name = "AccumulationCycleTime"
        self.set_setting(name, 0)

        # NumberKinetics
        name = "NumberKinectics"
        self.set_setting(name, 1)

        # KineticCycleTime
        name = "KineticCycleTime"
        self.set_setting(name, 0)

        # TriggerMode
        name = "TriggerMode"
        if self._caps.ulTriggerModes & AC_TRIGGERMODE_INTERNAL:
            self.set_setting(name, TriggerMode.INTERNAL)

        # FastExtTrigger
        name = "FastExtTrigger"
        self.set_setting(name, 0)

        # VSAmplitude
        name = "VSAmplitude"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_VSAMPLITUDE:
            self.set_setting(name, 2)

        # VSSpeed
        name = "VSSpeed"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_VREADOUT:
            self.set_setting(name, 0)

        # ReadOutMode
        name = "readout mode"
        if self._readout_modes:
            self.set_setting(name, 0)

        # PreAmpGain
        name = "PreAmpGain"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_PREAMPGAIN:
            self.set_setting(name, 1)

        # EMAdvanced
        name = "EMAdvanced"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_EMADVANCED:
            self.set_setting(name, 0)

        # Gain
        name = "gain"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_EMCCDGAIN:
            self.set_setting(name, 300)

        # Shutter
        name = "Shutter"
        self.set_setting(name, "ON")

        # while self.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"]:
        self.image["SINGLE_SCAN"]["DATA"] = ''
        self.image["SINGLE_SCAN"]["TIME"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
        print(tnow(), '1', end='')
        self.start_acquisition()
        # with self:
        #     StartAcquisition()
        print('2', end='')
                # while self._acquiring:
                #     print(f'3{self._acquiring}+{self.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"]}', end='')
                #     if not self.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"]:
                #         self.abort()
                #         break
                #     time.sleep(0.01)
                # print('4', end='')
                # with self:
                #     if GetTotalNumberImagesAcquired() == 1:
                #         binning = self._binning
                #         roi = self._roi
                #         width = roi.width // binning.h
                #         height = roi.height // binning.v
                #         data, i, j = GetImages(1, 1, width * height * 1)
                #         data = np.array(data.reshape(height, width))
                #         data = data[::-1, ::-1]
                #         self.image["SINGLE_SCAN"]["DATA"] = ','.join(['%d' % i for i in data.ravel().tolist()])
                #         self.image["SINGLE_SCAN"]["WIDTH"] = width
                #         self.image["SINGLE_SCAN"]["HEIGHT"] = height
                #         self.image["SINGLE_SCAN"]["TIME"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
                # print('5', np.mean(data))

            # # Shutter
            # name = "Shutter"
            # self.set_setting(name, "OFF")

        # except Exception as err:
        #     _logger.error("Error in single_scan_loop:", exc_info=err)

        # _logger.debug("... finished.")

    def get_single_scan_data(self):
        with self:
            if GetTotalNumberImagesAcquired() == 1:
                binning = self._binning
                roi = self._roi
                width = roi.width // binning.h
                height = roi.height // binning.v
                data, i, j = GetImages(1, 1, width * height * 1)
                data = np.array(data.reshape(height, width))
                data = data[::-1, ::-1]
                self.image["SINGLE_SCAN"]["DATA"] = ','.join(['%d' % i for i in data.ravel().tolist()])
                self.image["SINGLE_SCAN"]["WIDTH"] = width
                self.image["SINGLE_SCAN"]["HEIGHT"] = height
                self.image["SINGLE_SCAN"]["TIME"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
                print('5', np.mean(data))

    def kinetics_once(self, kin_num=200) -> None:
        # if not self.ccd_thread["KINETIC_ONCE"]["RUN"]:
        #     return

        # _logger.debug("Kinetics ...")

        # try:
        if self._acquiring:
            self.abort()

        # ReadMode
        name = "ReadMode"
        if self._caps.ulReadModes & AC_READMODE_FULLIMAGE:
            self.set_setting(name, ReadMode.IMAGE)

        # Binning
        name = "Binning"
        self.set_setting(name, microscope.Binning(1, 1))

        # Roi
        name = "Roi"
        # self.set_setting(name, microscope.ROI(1, 482, 1024, 60))
        self.set_setting(name, microscope.ROI(100, 482, 900, 60))

        self._set_image()

        # BaselineClamp
        name = "BaselineClamp"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_BASELINECLAMP:
            self.set_setting(name, True)

        # AcquisitionMode
        name = "AcquisitionMode"
        if self._caps.ulAcqModes & AC_ACQMODE_SINGLE:
            self.set_setting(name, AcquisitionMode.KINETICS)

        # FrameTransferMode
        name = "FrameTransferMode"
        if self._caps.ulAcqModes & AC_ACQMODE_FRAMETRANSFER:
            self.set_setting(name, 0)

        # ExposureTime
        name = "ExposureTime"
        self.set_setting(name, 0.002)

        # NumberAccumulations
        name = "NumberAccumulations"
        self.set_setting(name, 1)

        # AccumulationCycleTime
        name = "AccumulationCycleTime"
        self.set_setting(name, 0)

        # NumberKinetics
        name = "NumberKinectics"
        self.set_setting(name, kin_num)

        # KineticCycleTime
        name = "KineticCycleTime"
        self.set_setting(name, 0)

        # TriggerMode
        name = "TriggerMode"
        if self._caps.ulTriggerModes & AC_TRIGGERMODE_INTERNAL:
            self.set_setting(name, TriggerMode.EXTERNAL)

        # FastExtTrigger
        name = "FastExtTrigger"
        self.set_setting(name, 2)

        # VSAmplitude
        name = "VSAmplitude"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_VSAMPLITUDE:
            self.set_setting(name, 0)

        # VSSpeed
        name = "VSSpeed"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_VREADOUT:
            self.set_setting(name, 1)

        # ReadOutMode
        name = "readout mode"
        if self._readout_modes:
            self.set_setting(name, 0)

        # PreAmpGain
        name = "PreAmpGain"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_PREAMPGAIN:
            self.set_setting(name, 1)

        # EMAdvanced
        name = "EMAdvanced"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_EMADVANCED:
            self.set_setting(name, 1)

        # Gain
        name = "gain"
        if self._caps.ulSetFunctions & AC_SETFUNCTION_EMCCDGAIN:
            self.set_setting(name, 1000)

        # Shutter
        name = "Shutter"
        self.set_setting(name, "ON")

        self.start_acquisition()
            # with self:
            #     StartAcquisition()

        self.ccd_thread["KINETIC_ONCE"]["READY"] = True

        self.image["KINETICS"]["NUM"] = kin_num

            # while self._acquiring:
            #     if not self.ccd_thread["KINETIC_ONCE"]["RUN"]:
            #         self.abort()
            #         break
            #     time.sleep(0.01)

            # self.ccd_thread["KINETIC_ONCE"]["READY"] = False

            # # Shutter
            # name = "Shutter"
            # self.set_setting(name, "OFF")

            # with self:
            #     if GetTotalNumberImagesAcquired() == kin_num:
            #         binning = self._binning
            #         roi = self._roi
            #         width = roi.width // binning.h
            #         height = roi.height // binning.v
            #         data, i, j = GetImages(1, kin_num, width * height * kin_num)
            #         data = np.array(data.reshape(kin_num, height, width))
            #         data = data[:, ::-1, ::-1]
            #
            #         self.image["KINETICS"]["DATA"] = ','.join(['%d' % i for i in data.ravel().tolist()])
            #         self.image["KINETICS"]["NUM"] = kin_num
            #         self.image["KINETICS"]["WIDTH"] = width
            #         self.image["KINETICS"]["HEIGHT"] = height
            #         self.image["KINETICS"]["TIME"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')

            # self.ccd_thread["KINETIC_ONCE"]["RUN"] = False

        # except Exception as err:
        #     _logger.error("Error in kinetics:", exc_info=err)

        # _logger.debug("... finished.")

    def get_kinetics_once_data(self):
        kin_num = self.image["KINETICS"]["NUM"]
        with self:
            if GetTotalNumberImagesAcquired() == kin_num:
                binning = self._binning
                roi = self._roi
                width = roi.width // binning.h
                height = roi.height // binning.v
                data, i, j = GetImages(1, kin_num, width * height * kin_num)
                data = np.array(data.reshape(kin_num, height, width))
                data = data[:, ::-1, ::-1]

                self.image["KINETICS"]["DATA"] = ','.join(['%d' % i for i in data.ravel().tolist()])
                self.image["KINETICS"]["WIDTH"] = width
                self.image["KINETICS"]["HEIGHT"] = height
                self.image["KINETICS"]["TIME"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')

    def get_totcal_number_images_acquired(self):
        return int(GetTotalNumberImagesAcquired())

    def temperature_is_stabilized(self):
        """Return if the sensor temperature is stabilized."""
        with self:
            return GetTemperatureF()[0] == DRV_TEMP_STABILIZED

    def get_accumulate_time(self):
        """Query the actual accumulate time."""
        with self:
            exposure, accumulate, kinetic = GetAcquisitionTimings()
        return accumulate

    def get_kinetic_time(self):
        """Query the actual kinetic time."""
        with self:
            exposure, accumulate, kinetic = GetAcquisitionTimings()
        return kinetic

    def get_software_version(self):
        with self:
            return GetSoftwareVersion()

    def get_version_info(self):
        with self:
            sdk = GetVersionInfo(AT_SDKVersion, AT_VERSION_INFO_LEN)
            driver = GetVersionInfo(AT_DeviceDriverVersion, AT_VERSION_INFO_LEN)
        return [sdk, driver]

    def get_hardware_version(self):
        with self:
            return GetHardwareVersion()

    def print_version_info(self):
        hardware_info = dict(zip(['PCB', 'Flex', 'Dummy 1', 'Dummy 2', 'Firmware', 'Build'],
                                 self.get_hardware_version()))
        software_info = dict(zip(['EPROM', 'COF', 'Driver Rev', 'Driver Ver', 'DLL Rev', 'DLL Ver', 'SDK', 'Driver'],
                                 self.get_software_version() + self.get_version_info()))

        print('--------Hardware Infomation-----------')
        print(hardware_info)
        print('--------Software Information----------')
        print(software_info)
        print('--------------------------------------')

    def get_pixel_size(self):
        """Get pixel size in microns

        Returns:
            (xSize, ySize): The dimension of the pixels
        """
        with self:
            return GetPixelSize()

    def get_QE(self, wavelength):
        """Get Quantum Efficiency

        wavelength: unit is nm
        """
        with self:
            model = GetHeadModel().encode('utf-8')
            return GetQE(model, wavelength, 0)

    def _set_shutter(self, value):
        with self:
            if value == "ON":
                SetShutter(1, 1, 1, 1)
            elif value == "OFF":
                SetShutter(1, 2, 1, 1)
            else:
                _logger.error("Error in _set_shutter(value=%s)" % value)

    def _set_cooler_mode(self, mode):
        """
        int mode:
        1 - Temperature is maintained on ShutDown
        0 - Returns to ambient temperature on ShutDown
        """
        with self:
            if mode in (1, 0):
                SetCoolerMode(mode)
            else:
                _logger.error("Error in _set_cooler_mode(mode=%s)" % mode)
