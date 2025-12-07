import socket
from Sequencer import *

chapterNames = ('Zero', 'Zero', 'Zero', 'CCD', 'Zero', 'Cooling')
durations = ((1,), (1,), (10000,), (1161,), (10000,), (100000,))
body = ExportSequenceBody(chapterNames, durations)
durations, states, _ = CompileSequence(body)
SequencerQuery(durations, states, repeats=50)
