from scipy.special import genlaguerre
from numpy.lib.scimath import sqrt
import json
import sys
import os
import ast

us = 1
ms = 1000

class SBC_Sequence_Gen():

    def __init__(self, channel_load, mode_num, main_round_num):
        self.channel = channel_load
        self.mode_num = mode_num
        self.n_round_all = main_round_num 
        self.channels = self.channelGen()
        self.sbcseq = None
        self.alphabeta = ['x','y','z']

    def SBCSequence(self, n_round: int, pi_t: list, ita: list, zero_t: float, repump_t: float, repump_last: float) -> list:
        '''
        1. pi_t (pi_time) & ita (LD parameter) are list with length(mode_num), for xyz
        2. repump_t is time for repumping, repump_last is the last repumping time which is always longer than former(repump_t)
        3. zero_t is the delay time between each pi pulse
        4. alphabeta = ['x','y','z'] is used for naming 729_red_sth. , one can change the order for convenience
        '''
        seq = []
        for i in range(1, n_round):
            t = [] #pi_time for xyz
            for j in range(self.mode_num):
                t.append((sqrt(n_round-i+1)*pi_t[j])/genlaguerre(n_round-i,1)(ita[j]**2))
            for j in range(self.mode_num):
                seq.append(["zero",zero_t])           
                seq.append(["729_red_"+self.alphabeta[j],t[j]])
                seq.append(["zero",zero_t])
                seq.append(["854",repump_t])
        #Last cycle
        t = [] 
        for j in range(self.mode_num):
            t.append((sqrt(1)*pi_t[j])/genlaguerre(0,1)(ita[j]**2))
        for j in range(self.mode_num):
            seq.append(["zero",zero_t])           
            seq.append(["729_red_"+self.alphabeta[j],t[j]])
            seq.append(["zero",zero_t])
            if j == self.mode_num-1:
                seq.append(["854",repump_last])
            else:
                seq.append(["854",repump_t])

        seq.append(["zero",zero_t]) #zero between SBC and detection, Next step is detection 
        self.sbcseq = seq
        return seq

    def sliceSBC(self)->None:
        '''
        Slice_SBC.json gen
        '''
        Slice_SBC = {}
        Slice_SBC["slice_name"] = "one whole sbc cycle"
        Slice_SBC["slice_function"] = ""
        Slice_SBC["date"] = ""
        slice_info = {}
        slice_info["time_unit"] = "us"
        slice_info["channels"] = self.channels
        segments = {}
        for i in range(self.mode_num):
            segments["729_red_"+self.alphabeta[i]] = self.segmentGen("729_red_"+self.alphabeta[i])
        segments["zero"] = "0000 0000 0000 0000"
        segments["854"] = self.segmentGen("854")

        slice_info["segments"] = segments
        slice_info["sequence"] = self.sbcseq
        Slice_SBC["slice_info"] = slice_info
        with open(".\Sequence\Slice_SBC.json", "w+") as f:
            json.dump(Slice_SBC, f, indent=4)

    def seqSBC(self, threshold: int, scan_info: dict)->None:
        '''
        Seq_SBC.json gen
        '''
        Seq_SBC = {
                   "sequence_name": "sbc with detection",
                   "sequence_function": "",
                    "date": ""}
        sequence_info = {        
                   "time_unit": "us",
                   "repeat_times": self.n_round_all,
                    "threshold":threshold}
        slice = {"sbc":"Slice_SBC"}
        sequence_info["channels"] = self.channels
        sequence_info["segments"] = {}
        sequence_info["sequence"] = [["sbc",0.0]]
        sequence_info["slice"] = slice
        Seq_SBC["sequence_info"] = sequence_info
        Seq_SBC["scan_info"] = scan_info
        with open(".\Sequence\Seq_SBC.json", "w+") as f:
            json.dump(Seq_SBC, f, indent=4)

    def channelGen(self)->dict:
        channels = {}
        for i in range(len(self.channel)):
            channels[self.channel[i]] = i
        return channels

    def segmentGen(self, element:str)->str:
        index =  self.channel.index(element) 
        length = len(self.channel)
        sego = "0"*index + "1" + "0"*(length-1-index)
        seg = sego + "0"*(16-len(sego))
        return seg[0:4] + ' ' + seg[4:8] + ' ' + seg[8:12] + ' ' + seg[12:16]


#Default, changed below
channel_load = ["854", "729_red_x", "729_red_y","729_red_z"]
mode_num = 3

if __name__ == '__main__':
    if sys.argv[1] == '-h':
        print("\nThis is args content:\nn_round: int  pi_t: list  ita: list  zero_t: float  repump_t: float  repump_last: float")
        print("\n1. pi_t (pi_time) & ita (LD parameter) are list with length(mode_num), for xyz (mode refer to cooled dimension:1,2 or3)\
                \n2. repump_t is time for repumping, repump_last is the last repumping time which is always longer than former(repump_t)\
                \n3. zero_t is the delay time between each pi pulse\
                \n4. alphabeta = ['x','y','z'] is used for naming 729_red_sth. , one can change the order for convenience")
    elif sys.argv[1] == '-r':
        print("\n")
        print("1. One should switch the current file to the py's father file.\n   Please 'cd' to "+'"'+os.path.abspath(__file__)[0:-20]+'"')
        print("\n2. This py file must locate in Sequencer")
        print("\n3. The 729nm light should be named as 729_red_x, 729_red_y, 729_red_z.\n   The 854nm repumping light should be name as 854.\n   One just need to set the name in the channel_config,json file, the programme will load it.")
    else:
        with open(".\Sequence\Channel_Config.json","r") as f:
            content = json.load(f)
        channel_load = list(content['channels'].keys())
        mode_num =  len(ast.literal_eval(sys.argv[2]))
        main_round_num = 1        
        sbc_obj = SBC_Sequence_Gen(channel_load, mode_num, main_round_num)

        #gen seq
        sbc_obj.SBCSequence(int(sys.argv[1]),ast.literal_eval(sys.argv[2]),ast.literal_eval(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6]))

        #write slice
        sbc_obj.sliceSBC()

        #write main seq
        threshold = 1
        scan_info = {
                        "mode": "DDS frequency",
                        "item": "397AOM-C",
                        "unit": "MHz",
                        "start": 250.0,
                        "stop": 260.0,
                        "step": 1,
                        "default": 255.0
                    }
        sbc_obj.seqSBC(threshold, scan_info)
            