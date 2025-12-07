import numpy as np
import math
import base64
import io
import cv2
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_laplace
from skimage.measure import label
import matplotlib.pyplot as plt
def GLcvion(image, LoG_sigma=1.5, threshold=0.3):
    image = image-np.min(image)

    image_log = gaussian_laplace(image, LoG_sigma)

    image_log = 1 - (image_log - np.min(image_log)) / (np.max(image_log) - np.min(image_log))

    image_bn = np.where(image_log > threshold, 1, 0)

    image_lb = label(image_bn)

    return image_lb
def cvion_fast_1d(image, image_lb):
    ion_num = np.max(image_lb)
    para_num = 3
    para_cv = np.zeros((ion_num, para_num))
    for lb in range(1, ion_num+1):
        count = image[image_lb==lb]
        wgt = count / np.sum(count)
        pixel= np.where(image_lb==lb)
        pixel0 = int(np.average(pixel[0], weights=wgt))

        maxcount = np.max(count)
        s = np.count_nonzero(image_lb == lb)

        para_cv[lb-1,:]=np.array([maxcount, pixel0, s])

    return para_cv
def get_allcount_1d(data, ion_pos, d=2, ion_no=0, mode='SUM'):    #mode——简单求和|高斯加权求和
    # data = data-np.min(data)
    pixel0 = int(ion_pos[ion_no])
    if mode == 'SUM':
        count = data[:,pixel0 - d:pixel0 + d + 1]
        allcount = count.sum(axis=1)
        # allcount = count.sum()
    elif mode == 'GAUSS':
        roi = np.arange(pixel0-2*d, pixel0+2*d+1, 1)    #高斯加权平均的区域
        mask = np.exp(-(roi-pixel0)**2/2.0/d**2)
        allcount = np.dot(data[ :,pixel0-2*d:pixel0+2*d+1], mask)

    return allcount

def get_state_1d(data, ion_pos, countthr=4600, d=2, ion_no=[], mode='SUM'):
    data = data.sum(axis=1)

    if len(ion_no)==1:

        allcount = get_allcount_1d(data, ion_pos, d=d, ion_no=ion_no[0], mode=mode)
        state = np.zeros((1,1))
        state[0,0] = np.sum(allcount>countthr)/len(allcount)

    elif len(ion_no)==0:
        thrrawdata = np.zeros((ion_pos.shape[0], data.shape[0]))
        state = np.zeros((ion_pos.shape[0], 1))
        for i in range(ion_pos.shape[0]):
            allcount = get_allcount_1d(data, ion_pos, d=d, ion_no=i, mode=mode)
            thrrawdata[i, :] = allcount
            state[i,0] = np.sum(allcount>countthr)/len(allcount)
            # state[i,0]=allcount>countthr
    else:
        state = np.zeros((len(ion_no), 1))
        j = 0
        for i in ion_no:
            allcount = get_allcount_1d(data, ion_pos, d=d, ion_no=i, mode=mode)
            state[j, 0] = np.sum(allcount > countthr) / len(allcount)
            # state[j, 0] = allcount > countthr
            j+=1

    return state, thrrawdata
def threshold_error(Pcount,Dcount,threshold):
    Perror=np.sum(Pcount>threshold)/len(Pcount)
    Derror=np.sum(Dcount<threshold)/len(Dcount)
    Error=np.max([Perror,Derror])
    return Error
def find_threshold(Pcount,Dcount):
    min=1
    mins=-1
    for i in np.linspace(0,1000,101):
        if threshold_error(Pcount,Dcount,i)<min:
            min=threshold_error(Pcount,Dcount,i)
            mins=i
    return min,mins

if __name__ == "__main__":
    # detect all the ions in all images,use reptite==50 images to calculate the mean value


    ionposition=[]
    ionrange=[]
    maxcount=[]
    for t in range(0,100,10):
        name="MWScanTime_"+str(t+0.1)+"_Detection.npy"
        print(name)
        data=np.load(name)
        image=np.mean(data,0).flatten()
        
        imagelb=GLcvion(image,threshold=0.6)
        ionpara=cvion_fast_1d(image,imagelb)
        ionposition.append(ionpara[0,1])
        ionrange.append(ionpara[0,2])
        maxcount.append(ionpara[0,0])
        print(ionpara)
        if(ionpara.shape[0]!=1):
            Pixel=np.linspace(1,900,900)
            plt.plot(Pixel,image)
            plt.plot(ionpara[:,1],ionpara[:,0],"o")
            plt.show()


            #show the fluctution
    # plt.scatter(range(0,100,10),ionposition)
    # plt.ylabel("ion's position")
    # plt.xlabel("time")
    # plt.title("range of ion's position")
    # plt.ylim(424,430)
    # plt.yticks(np.arange(425,430,1))
    # plt.xticks(np.arange(0,110,10))
    # plt.show()
    # plt.scatter(range(0,100,10),maxcount)
    # plt.ylabel("ion's maxcount")
    # plt.xlabel("time")


    # plt.show()
    # plt.plot(range(0,100,10),ionrange)
    # plt.ylabel("ion's range")
    # plt.xlabel("time")

    # plt.ylim(0,7.5)
    # plt.yticks(np.arange(0,7,1))
    # plt.xticks(np.arange(0,110,10))
    # plt.show()



    # judge the state
    # ion_no=0
    # data=np.load("MWScanTime_0.1_Detection.npy")
    # image=np.mean(data,0).flatten()
        
    # imagelb=GLcvion(image,threshold=0.6)
    # ionpara=cvion_fast_1d(image,imagelb)
    # image=data[0].flatten()
    # print(get_allcount_1d(image, ionpara[:,1], int(np.ceil(ionpara[ion_no,2]/2)), ion_no, mode='SUM'))
    # print(get_state_1d(image,ionpara[:,1],1000,int(np.ceil(ionpara[ion_no,2]/2)))[0])

    # estimate the population
    ion_no=0
    data=np.load("MWScanTime_0.1_Detection.npy")
    image=np.mean(data,0).flatten()
        
    imagelb=GLcvion(image,threshold=0.6)
    ionpara=cvion_fast_1d(image,imagelb)
    population=[]
    for t in range(0,100,10):
        name="MWScanTime_"+str(t+0.1)+"_Detection.npy"
        print(name)
        # data=np.load("MWScanTime_"+str(t+0.1)+"_MW.npy")
        # image=np.mean(data,0).flatten()
        
        # imagelb=GLcvion(image,threshold=0.6)
        # ionpara=cvion_fast_1d(image,imagelb)
        # print(ionpara)
        data=np.load(name)
        image=np.mean(data,0).flatten()
        
        print(int(np.ceil(ionpara[ion_no,2]/2)))
        result=get_state_1d(data,ionpara[:,1],600,int(np.ceil(ionpara[ion_no,2]/2)))
        #result=get_state_1d(data,ionpara[:,1],600,3)
        print(result[0])

        #get the count distribution to calculate the threshold
        bins=np.linspace(-600,6000,20)
        # plt.hist(get_state_1d(data,ionpara[:,1],600,int(np.ceil(ionpara[ion_no,2]/2)))[1][0],bins,alpha=0.5,label="x")
        # plt.xlabel("photon counts")
        # plt.title(name)
        # plt.xlim([-600,6000])
        # plt.show()
        population.append(result[0][0,0])
    plt.scatter(range(0,100,10),population)
    plt.ylabel("population")
    plt.ylim([0,1.1])
    plt.xlabel("time")
    plt.title("Detction,threshold==600,error="+str(1-np.mean(population)))
    plt.show()
    population=[]
    for t in range(0,100,10):
        name="MWScanTime_"+str(t+0.1)+"_Pumping.npy"
        print(name)
        # data=np.load("MWScanTime_"+str(t+0.1)+"_MW.npy")
        # image=np.mean(data,0).flatten()
        
        # imagelb=GLcvion(image,threshold=0.6)
        # ionpara=cvion_fast_1d(image,imagelb)
        # print(ionpara)
        data=np.load(name)
        image=np.mean(data,0).flatten()
        result=get_state_1d(data,ionpara[:,1],600,int(np.ceil(ionpara[ion_no,2]/2)))
        #result=get_state_1d(data,ionpara[:,1],600,int(np.ceil(ionpara[ion_no,2]/2)))
        print(result[0])
        # plt.hist(get_state_1d(data,ionpara[:,1],600,int(np.ceil(ionpara[ion_no,2]/2)))[1][0],12)
        # plt.xlabel("photon counts")
        # plt.title(name)
        # plt.xlim([-600,6000])
        # plt.show()
        population.append(result[0][0,0])
    plt.scatter(range(0,100,10),population)
    plt.ylabel("population")
    plt.ylim([0,1])
    plt.xlabel("time")
    plt.title("Pumping,threshold==600,error="+str(np.mean(population)))
    plt.show()
    population=[]
    for t in range(0,100,10):
        name="MWScanTime_"+str(t+0.1)+"_MW.npy"
        print(name)
        # data=np.load("MWScanTime_"+str(t+0.1)+"_MW.npy")
        # image=np.mean(data,0).flatten()
        
        # imagelb=GLcvion(image,threshold=0.6)
        # ionpara=cvion_fast_1d(image,imagelb)
        # print(ionpara)
        data=np.load(name)
        image=np.mean(data,0).flatten()
        result=get_state_1d(data,ionpara[:,1],600,int(np.ceil(ionpara[ion_no,2]/2)))
        print(result[0])
        # plt.hist(get_state_1d(data,ionpara[:,1],600,int(np.ceil(ionpara[ion_no,2]/2)))[1][0],12)
        # plt.xlabel("photon counts")
        # plt.title(name)
        # plt.xlim([-600,6000])
        # plt.show()
        population.append(result[0][0,0])
    plt.scatter(range(0,100,10),population)
    plt.ylabel("population")
    plt.ylim([0,1])
    plt.xlabel("time")
    plt.title("MW,threshold==600")
    plt.show()
        

    









 