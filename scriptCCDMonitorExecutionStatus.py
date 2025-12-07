import socket
import keyboard
import time
from Data import *

run = True


def stop_fun():
    global run
    run = False


keyboard.add_hotkey('enter', stop_fun)

client = socket.socket()
client.connect(('192.168.33.2', 10030))
client.settimeout(0.5)

data = []

while run:
    client.send(b':STATus:EXECution?\n')
    recv = client.recv(1024).decode('utf-8').removesuffix('\n')

    if not recv == 'IDLE':
        print(tnow(), recv)

    time.sleep(0.01)


client.send(b'\n')
client.close()
