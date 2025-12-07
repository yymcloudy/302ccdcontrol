# -*- coding: utf-8 -*-
"""
the CCD Server on Andor iXon Ultra 888
"""

import socket
import time
from datetime import datetime, timedelta
from threading import Thread
from atmcd import *


def read_cache_init():
    read_cache[':DEBUg:INFO?'] = ''
    read_cache[':STATus:EXECution?'] = ''
    read_cache[':STATus:OPERation?'] = ''
    read_cache[':STATus:COOLermode?'] = ''
    read_cache[':STATus:TEMPerature:VALUe?'] = ''
    read_cache[':STATus:TEMPerature:STABilized?'] = ''
    read_cache[':STATus:LOOP:SINGlescan?'] = ''
    read_cache[':MEASure:KINEtics:RUN?'] = ''
    read_cache[':MEASure:KINEtics:READy?'] = ''
    read_cache[':MEASure:KINEtics:NUM?'] = ''
    read_cache[':SOURce:TEMPerature:SETPoint?'] = ''
    read_cache[':SOURce:IMAGe:SINGlescan:DATA?'] = ''
    read_cache[':SOURce:IMAGe:SINGlescan:WIDTH?'] = ''
    read_cache[':SOURce:IMAGe:SINGlescan:HEIGHT?'] = ''
    read_cache[':SOURce:IMAGe:SINGlescan:TIME?'] = ''
    read_cache[':SOURce:IMAGe:KINEtics:DATA?'] = ''
    read_cache[':SOURce:IMAGe:KINEtics:NUM?'] = ''
    read_cache[':SOURce:IMAGe:KINEtics:WIDTH?'] = ''
    read_cache[':SOURce:IMAGe:KINEtics:HEIGHT?'] = ''
    read_cache[':SOURce:IMAGe:KINEtics:TIME?'] = ''
    read_cache[':SOURce:IMAGe:NUMAcquired?'] = ''


def write_cache_init():
    write_cache[':STATus:OPERation '] = ''
    write_cache[':STATus:COOLermode '] = ''
    write_cache[':STATus:LOOP:SINGlescan '] = ''
    write_cache[':MEASure:KINEtics:RUN '] = ''
    write_cache[':MEASure:KINEtics:NUM '] = ''
    write_cache[':SOURce:TEMPerature:SETPoint '] = ''


def loop():
    # CCD execution status
    exe_stat = 'IDLE'

    while True:
        t0 = time.time()
        # read loop
        read_cache[':DEBUg:INFO?'] = ''
        read_cache[':STATus:EXECution?'] = f'{tnow()} {exe_stat} '
        read_cache[':STATus:OPERation?'] = ccd.status
        read_cache[':STATus:EXECution?'] += '1'
        read_cache[':STATus:COOLermode?'] = '%d' % ccd.get_setting("CoolerMode")
        read_cache[':STATus:EXECution?'] += '2'
        read_cache[':SOURce:TEMPerature:SETPoint?'] = '%.2f' % ccd.get_setting("TemperatureSetPoint")
        read_cache[':STATus:EXECution?'] += '3'
        if ccd.status == 'ON':
            read_cache[':STATus:TEMPerature:VALUe?'] = '%.2f' % ccd.get_setting("Temperature")
            read_cache[':STATus:TEMPerature:STABilized?'] = '1' if ccd.temperature_is_stabilized() else '0'
        read_cache[':STATus:EXECution?'] += '4'
        read_cache[':STATus:LOOP:SINGlescan?'] = 'ON' if ccd.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"] else 'OFF'
        read_cache[':STATus:EXECution?'] += '5'
        read_cache[':MEASure:KINEtics:RUN?'] = 'ON' if ccd.ccd_thread["KINETIC_ONCE"]["RUN"] else 'OFF'
        read_cache[':STATus:EXECution?'] += '6'
        read_cache[':MEASure:KINEtics:READy?'] = '1' if ccd.ccd_thread["KINETIC_ONCE"]["READY"] else '0'
        read_cache[':STATus:EXECution?'] += '7'
        read_cache[':MEASure:KINEtics:NUM?'] = '%d' % ccd.ccd_thread["KINETIC_ONCE"]["NUM"]
        read_cache[':STATus:EXECution?'] += '8'
        read_cache[':SOURce:IMAGe:SINGlescan:DATA?'] = ccd.image["SINGLE_SCAN"]["DATA"]
        read_cache[':STATus:EXECution?'] += '9'
        read_cache[':SOURce:IMAGe:SINGlescan:WIDTH?'] = '%d' % ccd.image["SINGLE_SCAN"]["WIDTH"]
        read_cache[':STATus:EXECution?'] += '10'
        read_cache[':SOURce:IMAGe:SINGlescan:HEIGHT?'] = '%d' % ccd.image["SINGLE_SCAN"]["HEIGHT"]
        read_cache[':STATus:EXECution?'] += '11'
        read_cache[':SOURce:IMAGe:SINGlescan:TIME?'] = ccd.image["SINGLE_SCAN"]["TIME"]
        read_cache[':STATus:EXECution?'] += '12'
        read_cache[':SOURce:IMAGe:KINEtics:DATA?'] = ccd.image["KINETICS"]["DATA"]
        read_cache[':STATus:EXECution?'] += '13'
        read_cache[':SOURce:IMAGe:KINEtics:NUM?'] = '%d' % ccd.image["KINETICS"]["NUM"]
        read_cache[':STATus:EXECution?'] += '14'
        read_cache[':SOURce:IMAGe:KINEtics:WIDTH?'] = '%d' % ccd.image["KINETICS"]["WIDTH"]
        read_cache[':STATus:EXECution?'] += '15'
        read_cache[':SOURce:IMAGe:KINEtics:HEIGHT?'] = '%d' % ccd.image["KINETICS"]["HEIGHT"]
        read_cache[':STATus:EXECution?'] += '16'
        read_cache[':SOURce:IMAGe:KINEtics:TIME?'] = ccd.image["KINETICS"]["TIME"]
        read_cache[':STATus:EXECution?'] += '17'
        if ccd.status == 'ON':
            read_cache[':SOURce:IMAGe:NUMAcquired?'] = '%d' % ccd.get_totcal_number_images_acquired()
            read_cache[':STATus:EXECution?'] += '18'

        # write loop
        for key, value in write_cache.items():
            if value:  # case value is not ''
                # exe_stat = key + value

                if key == ':STATus:OPERation ' and value in ('ON', 'OFF'):
                    if value == 'ON' and ccd.status == 'OFF':
                        ccd.initialize()
                    elif value == 'OFF' and ccd.status == 'ON':
                        # ccd.kill_ccd_thread()
                        ccd.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"] = False
                        ccd.ccd_thread["KINETIC_ONCE"]["RUN"] = False
                        if ccd._acquiring:
                            ccd.abort()
                        # Shutter
                        name = "Shutter"
                        ccd.set_setting(name, "OFF")
                        ccd.shutdown()
                if ccd.status == 'ON':
                    if key == ':STATus:COOLermode ' and value in ('0', '1'):
                        # ccd.kill_ccd_thread()
                        ccd.set_setting("CoolerMode", int(value))
                    if key == ':STATus:LOOP:SINGlescan ' and value in ('ON', 'OFF'):
                        # if value == 'ON' and not ccd.ccd_thread_is_alive():
                        if value == 'ON' and not ccd.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"] and not ccd.ccd_thread["KINETIC_ONCE"]["RUN"]:
                            ccd.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"] = True
                            ccd.single_scan_loop()
                            # ccd.ccd_thread["SINGLE_SCAN_LOOP"]["THREAD"] = Thread(target=ccd.single_scan_loop)
                            # ccd.ccd_thread["SINGLE_SCAN_LOOP"]["THREAD"].setDaemon(True)
                            # ccd.ccd_thread["SINGLE_SCAN_LOOP"]["THREAD"].start()
                        # elif value == 'OFF' and ccd.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"]:
                        elif value == 'OFF' and ccd.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"]:
                            ccd.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"] = False
                            if not ccd._acquiring:
                                print('6', end='')
                                ccd.get_single_scan_data()
                                print('7', end='')
                            else:
                                ccd.abort()
                                print(f'8{ccd._acquiring}+{ccd.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"]}', end='')
                            # Shutter
                            name = "Shutter"
                            ccd.set_setting(name, "OFF")
                            # ccd.kill_ccd_thread()
                    if key == ':MEASure:KINEtics:RUN ' and value in ('ON', 'OFF'):
                        # if value == 'ON' and not ccd.ccd_thread_is_alive():
                        if value == 'ON' and not ccd.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"] and not ccd.ccd_thread["KINETIC_ONCE"]["RUN"]:
                            ccd.ccd_thread["KINETIC_ONCE"]["RUN"] = True
                            ccd.kinetics_once(ccd.ccd_thread["KINETIC_ONCE"]["NUM"])
                            # ccd.ccd_thread["KINETIC_ONCE"]["THREAD"] = Thread(target=ccd.kinetics_once,
                            #                                               args=(ccd.ccd_thread["KINETIC_ONCE"]["NUM"],))
                            # ccd.ccd_thread["KINETIC_ONCE"]["THREAD"].setDaemon(True)
                            # ccd.ccd_thread["KINETIC_ONCE"]["THREAD"].start()
                        elif value == 'OFF' and ccd.ccd_thread["KINETIC_ONCE"]["RUN"]:
                            ccd.ccd_thread["KINETIC_ONCE"]["RUN"] = False
                            ccd.ccd_thread["KINETIC_ONCE"]["READY"] = False
                            # Shutter
                            name = "Shutter"
                            ccd.set_setting(name, "OFF")
                            if not ccd._acquiring:
                                ccd.get_kinetics_once_data()
                            # ccd.kill_ccd_thread()
                    if key == ':MEASure:KINEtics:NUM ':
                        try:
                            number = int(value)
                        except ValueError:
                            pass
                        else:
                            # ccd.kill_ccd_thread()
                            if number > 0:
                                ccd.ccd_thread["KINETIC_ONCE"]["NUM"] = number
                    if key == ':SOURce:TEMPerature:SETPoint ':
                        try:
                            number = int(float(value))
                        except ValueError:
                            pass
                        else:
                            # ccd.kill_ccd_thread()
                            tmp_min, tmp_max = ccd.describe_setting("TemperatureSetPoint")["values"]
                            if tmp_min <= number <= tmp_max:
                                ccd.set_setting("TemperatureSetPoint", number)

                write_cache[key] = ''  # reset write_cache

                exe_stat = 'IDLE'

        # single scan loop
        if ccd.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"]:
            if datetime.now() > datetime.strptime(ccd.image["SINGLE_SCAN"]["TIME"], '%Y-%m-%d %H:%M:%S.%f') + timedelta(seconds=2):
                print('sstimeout', end='')
                ccd.abort()
                print(tnow(), 'q1', end='')
                ccd.single_scan_loop()
                print('q2')
            if not ccd._acquiring:
                print('4', end='')
                ccd.get_single_scan_data()
                print(tnow(), '1', end='')
                ccd.start_acquisition()
                print('2', end='')
            else:
                print(f'3{ccd._acquiring}+{ccd.ccd_thread["SINGLE_SCAN_LOOP"]["RUN"]}', end='')

        if ccd.ccd_thread["KINETIC_ONCE"]["RUN"]:
            print('kinrunnum', ccd.get_totcal_number_images_acquired(), end=',')
            if not ccd._acquiring:
                print('kinrunend', ccd.get_totcal_number_images_acquired())
                ccd.ccd_thread["KINETIC_ONCE"]["RUN"] = False
                ccd.ccd_thread["KINETIC_ONCE"]["READY"] = False
                # Shutter
                name = "Shutter"
                ccd.set_setting(name, "OFF")
                ccd.get_kinetics_once_data()
        # print(time.time() - t0)

        time.sleep(0.05)


def tnow():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def new_dialog(conn, addr):
    print('%s,%s,%s:%s' % (tnow(), 'Online', addr[0], addr[1]))
    while True:
        try:
            recv = ''
            while True:
                recv += conn.recv(1024).decode('utf-8')
                if recv.endswith('\n'):
                    break
                time.sleep(0.01)
            cmd_list = recv.removesuffix('\n').split(';')
            res_list = []
            for cmdline in cmd_list:
                response = ''
                if cmdline in read_cache:  # case read
                    response = read_cache[cmdline]
                else:  # case write
                    for key in write_cache:
                        if cmdline.startswith(key):
                            write_cache[key] = cmdline.removeprefix(key)
                            response = '0'
                res_list.append(response)
            conn.send(('%s\n' % ';'.join(res_list)).encode('utf-8'))
        except:
            break
    conn.close()
    print('%s,%s,%s:%s' % (tnow(), 'Offline', addr[0], addr[1]))


def server_start():
    server = socket.socket()

    host = socket.gethostname()
    host = '192.168.33.2'
    port = 10030
    server.bind((host, port))

    max_num = 24  # maximum connections
    server.listen(max_num)  # wait for clients

    print('the CCD Server is Online.')

    while True:
        conn, addr = server.accept()
        conn.settimeout(None)

        # create a new thread for the new connection
        new_dialog_thread = Thread(target=new_dialog, args=(conn, addr))
        new_dialog_thread.setDaemon(True)  # set the parent to be a daemon thread
        new_dialog_thread.start()


if __name__ == '__main__':
    ctypes.WinDLL('winmm').timeBeginPeriod(1)

    read_cache = {}
    read_cache_init()

    write_cache = {}
    write_cache_init()

    logging.basicConfig(level=logging.DEBUG)

    ccd = AndorAtmcd()
    ccd.set_setting("TemperatureSetPoint", -68)
    ccd.set_setting("CoolerMode", 1)
    # yym
    # ccd.set_setting("TriggerMode", 4)

    read_thread = Thread(target=loop)
    read_thread.setDaemon(True)
    read_thread.start()

    server_start()
