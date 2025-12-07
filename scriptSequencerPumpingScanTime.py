from Sequencer import *
from Data import *
from Fit import *

logging.getLogger('Sequencer').disabled = True

res = []

for t in np.arange(0.1, 20, 0.5):
    chapterNames = ('Zero', 'Zero', 'Cooling', 'Pumping', 'Detection_Count')
    durations = ((1,), (1,), (3000,), (t,), (2000, 1, 1))
    # ExportSequenceFile('Sequence\\Detection_Scan_ZeroTime.seq', chapterNames, durations, exporthead=False)
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)

    data = np.array(SequencerQuery(durations, states, 100)[0, 0, :])
    res.append([t, np.mean(data)])
    print('%.1f %.2f' % (t, np.mean(data)))

PumpingScanTimeFile = np.array(res)


save({'PumpingScanTimeFile': PumpingScanTimeFile})
