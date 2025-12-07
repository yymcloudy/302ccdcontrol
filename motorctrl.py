# -*- coding: utf-8 -*-
"""
Created on Thu May  5 11:57:24 2022

@author: S210-CryoTrap
"""

from ctypes import *
# import sys
import clr
import System
import time





# sys.path.append(r'C:\Windows\Microsoft.NET\assembly\GAC_64\Newport.CONEXCC.CommandInterface\v4.0_2.0.0.3__aab368c79b10b8be')
# sys.path.append(r'C:\Newport\Motion Control\CONEX-CC\Bin')
a = clr.AddReference("Newport.CONEXCC.CommandInterface")
#
from CommandInterfaceConexCC import *
  

# motorctrlmodule = PyDLL('E:/PyPrograms/210sequencer/Newport.CONEXCC.CommandInterface.dll')
# print(motorctrlmodule.ConexCC)
# ctrller = motorctrlmodule.ConexCC()
# success = ctrller.OpenInstrument("COM20")

class Motor():
    def __init__(self, com="COM17", velocity=2.0):  # velocity refers to maximum moving velocity
        self.driver = ConexCC()
        self.connect = self.driver.OpenInstrument(com)  #open the connection
        self.velocity = velocity
        self.homing_velocity = velocity

        if self.connect == 0:
            print("connect successfully")
            self.setvelocity(velocity)
            self.sethomingvelocity(velocity)
            self.velocity = self.getvelocity()
            self.homing_velocity = self.gethomingvelocity()
            self.getstate()
            print("cur_pos is "+str(self.getpos()))
            print("velocity is "+str(self.velocity))
            print("controller state is "+str(self.state))

        else:
            print("connect unsuccessfully")

    def getdevices(self):
        pass

    def getstate(self): # get the state of the controller

        '''
            – 0A: NOT REFERENCED from RESET.
            – 0B: NOT REFERENCED from HOMING.
            – 0C: NOT REFERENCED from CONFIGURATION.
            – 0D: NOT REFERENCED from DISABLE.
            – 0E: NOT REFERENCED from READY.
            – 0F: NOT REFERENCED from MOVING.
            – 10: NOT REFERENCED - NO PARAMETERS IN MEMORY.
            – 14: CONFIGURATION.
            – 1E: HOMING.
            – 28: MOVING.
            – 32: READY from HOMING.
            – 33: READY from MOVING.
            – 34: READY from DISABLE.
            – 36: READY T from READY.
            – 37: READY T from TRACKING.
            – 38: READY T from DISABLE T.
            – 3C: DISABLE from READY.
            – 3D: DISABLE from MOVING.
            – 3E: DISABLE from TRACKING.
            – 3F: DISABLE from READY T.
            – 46: TRACKING from READY T.
            – 47: TRACKING from TRACKING.
        '''
        err_str = ''
        resp = ''
        resp2 = ''
        res, resp, resp2, errString = self.driver.TS(1, resp, resp2, err_str)

        if res == 0:
            self.state = resp2
            self.positioner_err = resp
        else:
            print("get state error, error string is"+errString)


    # def getconfiguration(self): # get the configuration setting(not changed even power off) of the controller
    #     para = ''
    #     err_str = ''
    #     res, para, err_str = self.driver.ZT(1, para, err_str)

    #     if res == 0:
    #         print(para)
    #         return para
    #     else:
    #         print("error! error string is "+err_str)
    #         return err_str

    def getrevision(self):
        rev = ''
        err_str = ''
        res, rev, err_str = self.driver.VE(1, rev, err_str)
        if res == 0:
            print("revision is"+rev)
        else:
            print("error! error string is "+err_str)

    def exit_disable_state(self):
        err_str = ''
        state = 1  # enable
        res, err_str = self.driver.MM_Set(1, state, err_str)
        if res != 0 or err_str != '':
            print('Oops: Leave Disable: result=%d,errString=\'%s\'' % (res, err_str))
        else:
            print('Exiting DISABLE state')
            time.sleep(0.2)

    def is_ready(self):  # to see whether the controller is ready or not
        self.getstate()

        if self.state in ('3D', '3C'):  # in DISABLE state
            self.exit_disable_state()
            time.sleep(0.2)
            self.getstate()
        elif self.state.startswith('0'):  # not referenced state
            self.homesearch()
            time.sleep(0.1)
            self.getstate()

        # ('32','33','34') means in READY state
        ready = self.positioner_err == '' and self.state in ('32', '33', '34')
        return ready

    def close(self):    # close the connection
        self.driver.CloseInstrument()


    def reconnect(self, com="COM17"):   # reconnect to the device
        self.close()
        self.driver.OpenInstrument(com)


    def reset(self):    #reset controller
        pass

    def homesearch(self):
        self.getstate()
        if self.state[0] == '0':
            err_str = ''
            res, err_str = self.driver.OR(1, err_str)
            if res != 0 or err_str != '':
                print('Oops: Find Home: result=%d,errString=\'%s\'' % (res, err_str))
            else:
                print('Finding Home')
            while True:
                self.getstate()
                if self.state == '32':
                    print('homing done!')
                    break
                time.sleep(0.1)

        else:
            print("homing forbbiden")

    def relativemove(self, distance):   # unit-mm, move distance mm from current position
        if self.is_ready():     #only when the controller is ready,the motor can move.
           err_str = ''
           res, err_str = self.driver.PR_Set(1, distance, err_str)
           if res != 0 or err_str != '':
               print('Oops: Move Relative: result=%d,errString=\'%s\'' % (res, err_str))
           else:
               print('Moving Relative %.4f mm' % distance)
           while True:
                self.getstate()
                if self.state == '33':
                    print('moving done!')
                    break
                time.sleep(0.1)


    def absolutemove(self, pos):    # move to pos mm
        if self.is_ready():     #only when the controller is ready,the motor can move.
           err_str = ''
           res, err_str = self.driver.PA_Set(1, pos, err_str)
           if res != 0 or err_str != '':
               print('Oops: Move Relative: result=%d,errString=\'%s\'' % (res, err_str))
           else:
               print('Moving to position %.4f mm' % pos)
           while True:
                self.getstate()
                if self.state == '33':
                    print('moving done!')
                    break
                time.sleep(0.1)


    def getpos(self):   # get the current poition and return position value in unit mm
        resp = 0
        err_str = ''
        res, resp, err_str = self.driver.TP(1, resp, err_str)

        return resp

    def getvelocity(self):      # get the maximum moving velocity in unit mm/s
        resp = 0
        err_str = ''
        res, resp, err_str = self.driver.VA_Get(1, resp, err_str)
        if res == 0:
            return resp
        else:
            return err_str

    def setvelocity(self, velocity):    # set the maximum moving velocity in unit mm/s
        if velocity > 2 or velocity < 0: #TRB-CC maximum speed is 2 mm/s
            velocity == 2
            print("the setting velocity is out of range")

        err_str = ''
        res, err_str = self.driver.VA_Set(1, velocity, err_str)

        if res == 0:
            print('velocity Set to %.1f mm/s' % velocity)
            self.velocity = velocity
        else:
            print("velocity set error!")

    def gethomingvelocity(self):        # set the maximum homesearching velocity in unit mm/s
        resp = 0
        err_str = ''
        res, resp, err_str = self.driver.OH_Get(1, resp, err_str)
        if res == 0:
            return resp
        else:
            return err_str

    def sethomingvelocity(self, velocity):  # get the maximum homesearching velocity in unit mm/s
        if velocity > 2 or velocity < 0: #TRB-CC maximum speed is 2 mm/s
            velocity == 2
            print("the setting homing velocity is out of range")

        err_str = ''
        res, err_str = self.driver.OH_Set(1, velocity, err_str)

        if res == 0:
            print('homing velocity Set to %.1f mm/s' % velocity)
            self.homing_velocity = velocity
        else:
            print("homing velocity set error!")


if __name__=='__main__':
    motor = Motor(com="COM20", velocity=2.0)
    s = motor.state
    # motor.getrevision()
    # motor.absolutemove(11.2)
    # motor.relativemove(0.045)
    pos = motor.getpos()
    print(s, pos)
    motor.close()

