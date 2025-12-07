import matplotlib.pyplot as plt
from Sequencer import *
import numpy as np

logging.getLogger('Sequencer').disabled = True

_, body = ImportSequenceFile('Sequence\\Cooling.seq')
durations, states, _ = CompileSequence(body)

figID = 1
plt.figure(figID, figsize=(10, 10))
while True:
    if not plt.fignum_exists(figID):
        break

    data = SequencerQuery(durations, states, 100)[0, 0, :]

    plt.clf()
    plt.hist(data)
    plt.xlabel('Counts')
    plt.ylabel('Times')
    plt.title(np.mean(data), fontdict={'fontsize': 50})
    plt.ion()
    plt.pause(0.1)
    plt.ioff()
