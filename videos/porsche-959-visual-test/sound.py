"""Original atmospheric score and synchronised foley for the five-second test."""

from argparse import ArgumentParser
from pathlib import Path
import wave

import numpy as np
from scipy.signal import butter, sosfilt

SR=48000
DUR=5
RNG=np.random.default_rng(959)


def band(n,low,high):
    return sosfilt(butter(3,(low,high),btype="bandpass",fs=SR,output="sos"),RNG.normal(size=n))


def time(seconds):
    return np.arange(round(seconds*SR))/SR


def impact(seconds, low, high, decay, pitch):
    t=time(seconds)
    env=(1-np.exp(-t*1100))*np.exp(-t*decay)
    phase=2*np.pi*(pitch*t+(pitch*.35)*(1-np.exp(-t*27))/27)
    return (band(len(t),low,high)*.71+np.sin(phase)*.54)*env


def score():
    t=time(DUR)
    mix=np.zeros((len(t),2))
    room=band(len(t),44,540)
    left_air=band(len(t),235,1780)
    right_air=band(len(t),230,1760)
    pulse=.55+.22*np.sin(2*np.pi*.46*t)+.13*np.sin(2*np.pi*.80*t+.5)
    rise=np.clip((t-.03)/.64,0,1)
    wash=rise*(1-.32*np.exp(-((t-2.8)/.33)**2))
    for channel,phase,air in ((0,.0,left_air),(1,.50,right_air)):
        fundamental=np.sin(2*np.pi*(36.71*t+.8*np.sin(.70*t))+.12*phase)
        tension=np.sin(2*np.pi*55.0*t+.8*np.sin(1.03*t+phase))
        grit=np.sin(2*np.pi*73.42*t+.2*np.sin(4.2*t+phase))
        upper=np.sin(2*np.pi*146.84*t+2.1*np.sin(1.31*t+phase))
        mix[:,channel]=(fundamental*.032+tension*.024+grit*.014+upper*.011)*pulse*wash+room*.036+air*.011

    def insert(when,signal,gain,pan=0):
        offset=round(when*SR)
        signal=signal[:len(mix)-offset]
        level=np.array([np.sqrt((1-pan)/2),np.sqrt((1+pan)/2)])
        mix[offset:offset+len(signal)]+=signal[:,None]*gain*level

    for when,pan,gain in ((.47,-.40,.12),(.96,-.28,.145),(1.45,-.21,.16),(1.94,-.15,.13)):
        insert(when,impact(.23,65,650,20,68),gain,pan)
        insert(when+.043,impact(.13,310,4300,30,112),gain*.38,pan)
    fabric=time(.63)
    insert(2.23,band(len(fabric),560,3550)*np.sin(np.pi*fabric/fabric[-1])**2,.068,.29)
    hit=84/30
    insert(hit,impact(.51,90,5230,21,104),.68,.05)
    insert(hit+.009,impact(.23,250,11300,30,281),.25,.17)
    paper=time(.19)
    insert(3.12,band(len(paper),930,7100)*np.sin(np.pi*paper/paper[-1])**2,.07,.27)
    insert(3.54,impact(.64,40,680,8,56),.31,-.08)
    t2=time(1.45)
    insert(3.55,np.sin(2*np.pi*(62*t2+.12*np.sin(8*t2)))*np.sin(np.pi*t2/1.45)**1.3,.055)
    mix*=np.clip(t/.035,0,1)[:,None]*np.clip((DUR-t)/.24,0,1)[:,None]
    return np.tanh(mix*1.20)*.88


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    path=parser.parse_args().output
    with wave.open(str(path),"wb") as wav:
        wav.setparams((2,2,SR,0,"NONE",""))
        wav.writeframes((score()*32767).astype("<i2").tobytes())


if __name__=="__main__":
    main()
