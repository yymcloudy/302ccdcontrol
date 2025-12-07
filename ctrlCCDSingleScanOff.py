import socket
import time
import numpy as np
import matplotlib.pyplot as plt
from Sequencer import *
from CVIONS import *
from Data import *


def ctrl_ccd_single_scan(stat):
    if stat == 'ON':
        client_ccd.send(b':STATus:LOOP:SINGlescan ON\n')
        client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

        while True:
            client_ccd.send(b':STATus:LOOP:SINGlescan?\n')
            if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
                break
            time.sleep(0.05)

    elif stat == 'OFF':
        client_ccd.send(b':STATus:LOOP:SINGlescan OFF\n')
        client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

        while True:
            client_ccd.send(b':STATus:LOOP:SINGlescan?\n')
            if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
                break


client_ccd = socket.socket()
client_ccd.connect(('192.168.33.2', 10030))
client_ccd.settimeout(0.5)

ctrl_ccd_single_scan('OFF')

client_ccd.send(b'\n')
client_ccd.close()
