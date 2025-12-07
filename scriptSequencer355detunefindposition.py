import matplotlib.pyplot as plt
from Sequencer import *
import numpy as np

logging.getLogger('Sequencer').disabled = True

_, body = ImportSequenceFile('Sequence\\355_AWG_AODrabi.seq')
durations, states, _ = CompileSequence(body)

figID = 1
plt.figure(figID)
while True:
    if not plt.fignum_exists(figID):
        break

    data = np.array(SequencerQuery(durations, states, 200)[0, 0, :])
    state = np.count_nonzero(data > 1) * 1.0 / data.shape[0]

    plt.clf()
    plt.hist(data)
    plt.xlabel('Counts')
    plt.ylabel('Times')
    plt.title('%.2f  %.2f' % (np.mean(data), state * 100.), fontdict={'fontsize': 50})
    plt.ion()
    plt.pause(0.1)
    plt.ioff()
