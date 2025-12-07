import matplotlib.pyplot as plt
from Sequencer import *
import socket
from Data import *
from Fit import *

logging.getLogger('Sequencer').disabled = True

res = []

for t in np.arange(0.1, 50000, 1000):
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Detection_EOM147ON_Count')
    durations = ((1,), (1,), (10000,), (1,), (t, 1, 1))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    data = np.array(SequencerQuery(durations, states, 200)[0, 0, :])
    count = np.mean(data)
    res.append([t, count])
    print('%.1f %.2f' % (t, count))

LeakageDetectionEOM147OnFile = np.array(res)

save({'LeakageDetectionEOM147OnFile': LeakageDetectionEOM147OnFile})

res = []

for t in np.arange(0.1, 50000, 1000):
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Detection_Count')
    durations = ((1,), (1,), (10000,), (1,), (t, 1, 1))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    data = np.array(SequencerQuery(durations, states, 200)[0, 0, :])
    count = np.mean(data)
    res.append([t, count])
    print('%.1f %.2f' % (t, count))

LeakageDetectionFile = np.array(res)

save({'LeakageDetectionFile': LeakageDetectionFile})

# res = []
#
# for t in np.arange(0.1, 4000, 100):
#     chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'Detection_Count')
#     durations = ((1,), (1,), (1000,), (1,), (50,), (1,), (t, 1, 1))
#     body = ExportSequenceBody(chapterNames, durations)
#     durations, states, _ = CompileSequence(body)
#
#     data = np.array(SequencerQuery(durations, states, 200)[0, 0, :])
#     count = np.mean(data)
#     res.append([t, count])
#     print('%.1f %.2f' % (t, count))
#
# LeakagePumpingFile = np.array(res)
#
# save({'LeakagePumpingFile': LeakagePumpingFile})

