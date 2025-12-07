import numpy as np
import os
import serial
import time
import logging
import re

_logger = logging.getLogger(__name__)
# logging.basicConfig(level=os.environ.get("LOGLEVEL", "DEBUG"))

# Load the sequencer dll for compiling the sequence packet using C API
# DLL interface is disabled by default
# Pure python interface will be invoked
# os.add_dll_directory(os.getcwd())
# _dll = ctypes.CDLL('SequencerPacket.dll')

# def SequencerPacketDll(durations, states, repeats=100, trigger=0):
#     n = len(durations)
#     durations = np.array(np.array(durations)*200, dtype=np.int64)
#     if n <= 12:
#         extra = 12 - len(durations)
#     else:
#         extra = -(n + 3) % 5
#     packet = b''
#     seq = ctypes.create_string_buffer(10)
#     _dll.StartPacket(seq, repeats, trigger)
#     packet += seq
#     for i in range(n):
#         _dll.SeqPacket(seq, ctypes.c_uint64(
#             durations[i]), states[i].encode('utf-8'))
#         packet += seq
#     for i in range(extra):
#         _dll.SeqPacket(seq, 1, b'0'*32)
#         packet += seq
#     seq = ctypes.create_string_buffer(30)
#     _dll.SeqFinish(seq)
#     packet += seq
#     return packet


# Configure sequencer serial port
Sequencer = serial.Serial('COM22', baudrate=4000000, stopbits=2)


def ImportSequenceFile(filename):
    with open(filename, 'r') as file:
        sequence = file.read()
        sequenceHead, sequenceBody = re.split(r'[\s-]*[-]+[\s-]*', sequence)
    return sequenceHead, sequenceBody


def ExtractHeads(sequenceHead):
    heads = re.findall(r'(?<=[(])[\s,\w]+(?=[)])', sequenceHead)
    chapters = [re.match(r'[a-zA-Z0-9_]+(?=[ \s,])', head).group() for head in heads]
    states = [tuple(map(lambda x: x.replace(' ', ''), re.findall(
        r'(?<=[,\s])[\d ]+', head))) for head in heads]
    return dict(zip(chapters, states))


def ExtractChapterDurations(sequenceBody):
    pulses = re.findall(r'[a-zA-Z0-9_]+[(][\d,\n .]+[)]', sequenceBody)
    chapterNames = [re.match(r'[a-zA-Z0-9_]+', pulse).group() for pulse in pulses]
    durations = [tuple(map(lambda x: x.replace(' ', ''), re.findall(r'(?<=[(\s,])[\d. ]+(?=[) ,\s])', pulse))) for pulse
                 in pulses]
    return chapterNames, durations


def CompileSequence(sequenceBody, sequenceHead=None):
    if sequenceHead is None:
        sequenceHead, _ = ImportSequenceFile('Head.seq')
    headDict = ExtractHeads(sequenceHead)
    chapterNames, durations = ExtractChapterDurations(sequenceBody)
    compiledString = ''
    compiledStates = ()
    compiledDurations = ()
    for name, duration in zip(chapterNames, durations):
        compiledString += f'#{name}\n'
        states = headDict[name]
        compiledDurations += duration
        compiledStates += states
        for state, period in zip(states, duration):
            compiledString += f'{period} {state}\n'
    return compiledDurations, compiledStates, compiledString


def ExportSequenceHead(chapterNames, headDict=None):
    if headDict is None:
        head, _ = ImportSequenceFile('Head.seq')
        headDict = ExtractHeads(head)
    sequenceHead = ''.join(
        [f'Chapter({chapter},\n' + ',\n'.join(headDict[chapter]) + ')\n' for chapter in set(chapterNames)])
    return sequenceHead


def ExportSequenceBody(chapterNames, durations):
    sequenceBody = '\n'.join(
        [f'{chapter}(' + ', '.join(map(str, duration)) + ')' for chapter, duration in zip(chapterNames, durations)])
    return sequenceBody


def ExportSequenceFile(filename, chapterNames, durations, headDict=None, exporthead=True):
    sequenceBody = ExportSequenceBody(chapterNames, durations)
    sequenceHead = ExportSequenceHead(chapterNames, headDict)
    with open(filename, 'w+') as file:
        if exporthead:
            file.write(sequenceHead)
        file.write('----------------\n')
        file.write(sequenceBody)
    return filename


def DataChapters(states):
    """return index of data chapters and total number of data chapters
    """
    dataPositions = map(lambda s: int(s[27] == '1'), states)
    idx = [i for i, j in enumerate(dataPositions) if j == 1]
    return len(idx), idx


def TimeStamp(duration):
    """Time stamp encoding

    Args:
        duration (int): number of clock period

    Returns:
        int: encoded time stamp
    """
    duration = np.int64(41 - duration)
    res = np.int64(0)
    for i in range(40):
        t = duration & ((1 << (i + 1)) - 1)
        res |= (np.int64((t < i) | (t >= (1 << i) + i)) << i)
    return res


def StartPacket(repeats=100, trigger=0):
    packet = [0] * 10
    packet[0] = 0x80 if trigger else 0x90
    packet[7] = (repeats >> 16) & 0xFF
    packet[8] = (repeats >> 8) & 0xFF
    packet[9] = repeats & 0xFF
    return packet


def SeqPacket(duration, state='0' * 32):
    duration = TimeStamp(duration)
    if len(state) == 24:
        state = state[0:16] + '00000000' + state[16:]
    state = int(state, 2)
    packet = [0] * 10
    packet[0] = 0x40
    packet[1] = (duration >> 32) & 0xFF
    packet[2] = (duration >> 24) & 0xFF
    packet[3] = (duration >> 16) & 0xFF
    packet[4] = (duration >> 8) & 0xFF
    packet[5] = duration & 0xFF
    packet[6] = (state >> 24) & 0xFF
    packet[7] = (state >> 16) & 0xFF
    packet[8] = (state >> 8) & 0xFF
    packet[9] = state & 0xFF
    return packet


def SeqFinish():
    packet = [0] * 30
    packet[0:10] = SeqPacket(8, '0' * 32)
    packet[10:20] = SeqPacket(2, '0' * 32)
    packet[20:30] = SeqPacket(1, '0' * 32)
    packet[20] = 96
    # packet = [64, 252, 0, 0, 0, 29, 0, 0, 0, 0, 64, 0, 0, 0, 0, 39, 0, 0, 0, 0, 96, 0, 0, 0, 0, 38, 0, 0, 0, 0]
    return packet


def SequencerPacket(durations, states, repeats=100, trigger=0):
    """Sequencer accepted bytes data according to the configurations

    Args:
        durations ([float]*N): time in micro second, minimal segment is 0.005us
        states ([str]*N): a list of states in 24 or 32 bit string
        repeats (int, optional): repeats of sequence. Defaults to 100.
        trigger (int, optional): Trigger for board. Defaults to 0.

    Returns:
        ndarray of bytes: bytes data written to serial port
    """
    n = len(durations)
    durations = np.array(np.array(durations, dtype=float) * 200, dtype=np.int64)
    if n <= 12:
        extra = 12 - len(durations)
    else:
        extra = -(n + 3) % 5
    packet = [0] * 10 * (4 + extra + n)
    packet[:10] = StartPacket(repeats, trigger)
    for i in range(n):
        packet[10 * (i + 1):10 * (i + 2)] = SeqPacket(durations[i], states[i])
    for i in range(extra):
        packet[10 * (i + 1 + n):10 * (i + 2 + n)] = SeqPacket(1)
    packet[-3 * 10:] = SeqFinish()
    return np.array(packet, dtype=np.uint8)


def SequencerQuery(durations, states, repeats=100, trigger=0):
    """Every counter will return 3-byte data, namely a 24-bit register, the inputs are listed by different data chapters, and the every chapter consists of 3-byte data for every single counter and 4 counters with repeats.

    Args:
        durations (list): durations in micro second
        states (list): state string of 24 or 32 bit, it will expanded to 32 bit if 24 given
        repeats (int, optional): repeats of sequence. Defaults to 100.
        trigger (int, optional): the trigger if the sequence will be triggered by an external trigger TTL. Defaults to 0.
    """
    dataChapters, _ = DataChapters(states)
    _logger.debug('Data Chapter Numbers: %d', dataChapters)
    packet = SequencerPacket(durations, states, repeats, trigger)
    data = None
    readoutSize = 3 * 4 * repeats * dataChapters
    _logger.debug('Readout size: %d', readoutSize)
    with Sequencer as seq:
        seq.set_buffer_size(409600)
        seq.reset_input_buffer()
        seq.reset_output_buffer()
        seq.write(bytes(packet))

        start = time.time()
        # seq.flush()
        if dataChapters > 0:
            while seq.in_waiting < readoutSize:
                _logger.debug('Sequencer bytes in waiting: %d', seq.in_waiting)
                time.sleep(0.05)
            data = np.array(list(seq.read(readoutSize)))
            data = np.reshape(np.array([65536, 256, 1]).dot(data.reshape((3, -1), order='F')),
                              (dataChapters, 4, -1), order='F')
        end = time.time()
        _logger.info('Process time: %f s', end - start)

    return data
