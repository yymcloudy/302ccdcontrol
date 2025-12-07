import socket
from Sequencer import *
from Data import *
from CVIONS import *
from motorctrl import *
from testpopulationV2 import *
logging.getLogger('Sequencer').disabled = True

client_ccd = socket.socket()
client_ccd.connect(('192.168.32.200', 10030))
client_ccd.settimeout(None)



def get_image():
        repeats = 50

        client_ccd.send(b':MEASure:KINEtics:NUM %d\n' % repeats)
        client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

        while True:
            client_ccd.send(b':MEASure:KINEtics:NUM?\n')
            recv = client_ccd.recv(1024).decode('utf-8').removesuffix('\n')
            if int(float(recv)) == repeats:
                break

        client_ccd.send(b':MEASure:KINEtics:RUN ON\n')
        client_ccd.recv(1024).decode('utf-8').removesuffix('\n')

        while True:
            client_ccd.send(b':MEASure:KINEtics:RUN?\n')
            if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'ON':
                break

        while True:
            client_ccd.send(b':MEASure:KINEtics:READy?\n')
            if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == '1':
                break

        SequencerQuery(durations, states, repeats)

        while True:
            client_ccd.send(b':MEASure:KINEtics:RUN?\n')
            if client_ccd.recv(1024).decode('utf-8').removesuffix('\n') == 'OFF':
                break

            time.sleep(0.1)

        client_ccd.send(b':SOURce:IMAGe:KINEtics:NUM?\n')
        num = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

        client_ccd.send(b':SOURce:IMAGe:KINEtics:WIDTH?\n')
        width = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

        client_ccd.send(b':SOURce:IMAGe:KINEtics:HEIGHT?\n')
        height = int(client_ccd.recv(1024).decode('utf-8').removesuffix('\n'))

        client_ccd.send(b':SOURce:IMAGe:KINEtics:DATA?\n')
        recv = ''

        while True:
            recv += client_ccd.recv(1000000).decode('utf-8')
            if recv.endswith('\n'):
                break

            time.sleep(0.01)

        image = np.array([int(i) for i in recv.removesuffix('\n').split(',')]).reshape(num, height, width).astype(
            np.float64)
        for i in range(image.shape[0]):
            image[i, :, :] -= background(image[i, :, :])

        return image
    
    

if __name__ == "__main__":
    # get the current position and state of motor 
    # motor = Motor(com="COM6", velocity=2.0)
    # s = motor.state
    # pos = motor.getpos()
    # # motor.absolutemove(7.478)
    # print(s, pos)
    # from D and  P get ion's position and threshold
    ion_no=0

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (1,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    image = get_image()
    np.save("detection.npy",image)
    imageD=np.mean(image,0).flatten()
        
    imagelb=GLcvion(imageD,threshold=0.6)
    bins=np.linspace(-600,6000,12)
    ionpara=cvion_fast_1d(imageD,imagelb)
    print(ionpara)
    result = get_state_1d(image, ionpara[:, 1], 600, int(np.ceil(ionpara[ion_no, 2] / 2)))
    Dcount = result[1][0]
    plt.hist(get_state_1d(image,ionpara[:,1],600,int(np.ceil(ionpara[ion_no,2]/2)))[1][0],bins,alpha=0.5,label="D")
    
    
    # np.save("CCDData\\355CarrierRabiScanTime_%.1f_Detection.npy" % t, image)

    chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
    durations = ((1,), (1,), (10000,), (1,), (50,), (1,), (615,), (2000,), (4438,), (50000,))
    body = ExportSequenceBody(chapterNames, durations)
    durations, states, _ = CompileSequence(body)
    image = get_image()
    np.save("pumping.npy",image)
    plt.hist(get_state_1d(image,ionpara[:, 1],600,int(np.ceil(ionpara[ion_no,2]/2)))[1][0],bins,alpha=0.5,label="P")
    result = get_state_1d(image, ionpara[:, 1], 600, int(np.ceil(ionpara[ion_no, 2] / 2)))
    Pcount = result[1][0]
    plt.xlabel("photon counts")
    
    plt.show()
    # np.save("CCDData\\355CarrierRabiScanTime_%.1f_Pumping.npy" % t, image)
    rabitime=25
    step=0.001
    xrange=5
    yrange=0
    maxpopulation=0
    maxposition=motor.getpos()
    populationlist=[]
    # threshold=600
    optimized_threshold=find_threshold(Pcount,Dcount)[1]
    print(optimized_threshold)
    motor.relativemove(-step * xrange)
    for i in range(2*xrange):
        
        chapterNames = ('Zero', 'Zero', 'Cooling', 'Zero', 'Pumping', 'Zero', 'RamanAG','Zero', 'CCD', 'Detection', 'Zero', 'Cooling')
        durations = ((1,), (1,), (10000,), (1,), (50,), (1,),  (rabitime,), (1,), (615,), (2000,), (4438,), (1,))
        body = ExportSequenceBody(chapterNames, durations)
        durations, states, _ = CompileSequence(body)
        image = get_image()
        result=get_state_1d(image,ionpara[:,1],optimized_threshold,int(np.ceil(ionpara[ion_no,2]/2)))
        print(result[0])
        # plt.hist(get_state_1d(data,ionpara[:,1],600,int(np.ceil(ionpara[ion_no,2]/2)))[1][0],12)
        # plt.xlabel("photon counts")
        # plt.title(name)
        # plt.xlim([-600,6000])
        # plt.show()
        populationlist.append(result[0][ion_no,0])
        if result[0][ion_no,0]>maxpopulation:
            maxpopulation=result[0][ion_no,0]
            maxposition=motor.getpos()
        motor.relativemove(step)
    if maxpopulation>0.4:
        print("find position successfully")
        motor.absolutemove(maxposition)
    else:
        print("can not find position")
        motor.absolutemove(pos)
    plt.ion()
    plt.figure()
    plt.plot(np.linspace(-xrange*step,xrange*step,len(populationlist)),populationlist)
    plt.ylabel("population")
    plt.xlabel("position of motor")
    plt.ioff()
    plt.show()




client_ccd.send(b'\n')
client_ccd.close()
