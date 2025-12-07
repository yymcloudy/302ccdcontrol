import socket
import time
from datetime import datetime
import numpy as np
import matplotlib.pyplot as plt

client = socket.socket()
client.connect(('192.168.33.2', 10030))
client.settimeout(0.5)

client.send(b':MEASure:KINEtics:RUN OFF\n')
print(client.recv(1024).decode('utf-8').removesuffix('\n'))

client.send(b'\n')
client.close()