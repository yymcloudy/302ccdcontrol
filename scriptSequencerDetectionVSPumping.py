import matplotlib.pyplot as plt
from Sequencer import *
import numpy as np

logging.getLogger('Sequencer').disabled = True

_, body1 = ImportSequenceFile('Sequence\\Detection.seq')
durations1, states1, _ = CompileSequence(body1)

_, body0 = ImportSequenceFile('Sequence\\Pumping.seq')
durations0, states0, _ = CompileSequence(body0)

figID = 1
plt.figure(figID, figsize=(15, 10))
while True:
    if not plt.fignum_exists(figID):
        break

    data1 = np.array(SequencerQuery(durations1, states1, 100)[0, 0, :])
    state1 = np.count_nonzero(data1 > 1) * 1.0 / data1.shape[0]

    data0 = np.array(SequencerQuery(durations0, states0, 100)[0, 0, :])
    state0 = np.count_nonzero(data0 > 1) * 1.0 / data0.shape[0]

    plt.clf()
    plt.subplot(1, 2, 1)
    plt.hist(data1)
    plt.xlabel('Counts')
    plt.ylabel('Times')
    plt.title('%.2f  %.2f' % (np.mean(data1), state1 * 100.), fontdict={'fontsize': 50})
    plt.subplot(1, 2, 2)
    plt.hist(data0)
    plt.xlabel('Counts')
    plt.ylabel('Times')
    plt.title('%.2f  %.2f' % (np.mean(data0), state0 * 100.), fontdict={'fontsize': 50})
    plt.ion()
    plt.pause(0.1)
    plt.ioff()
