"""Reuse the YUB Gemini take, then mix a custom cinematic score and foley."""

from argparse import ArgumentParser
import importlib
import json
import math
from pathlib import Path
import sys
import wave

import numpy as np
from scipy.signal import butter,sosfilt

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
shared=importlib.import_module("videos.porsche-959.src.audio")
shared.EPISODE=Path(__file__).resolve().parent
shared.DURATION=24.0
SR=48000
DURATION=24
RNG=np.random.default_rng(1999)


def time(seconds):
    return np.arange(round(seconds*SR))/SR


def noise(n,lo,hi):
    return sosfilt(butter(3,(lo,hi),fs=SR,btype="bandpass",output="sos"),RNG.normal(size=n))


def percussion(d,pitch,decay,lo=130,hi=5300):
    t=time(d)
    env=(1-np.exp(-t*800))*np.exp(-t*decay)
    phase=2*np.pi*(pitch*t+pitch*.20*(1-np.exp(-48*t))/48)
    return (.59*np.sin(phase)+.62*noise(len(t),lo,hi))*env


def motor(seconds,road):
    t=time(seconds)
    if road:
        rpm=np.interp(t,(0,.4,1.70,1.86,2.01,2.79,3.47,4.73),
                         (3100,3660,5920,5750,4400,5000,5650,6450))
        envelope=np.interp(t,(0,.12,1.70,1.88,2.01,4.5,seconds),
                            (.0,.84,.92,.38,.82,.95,.0))
    else:
        rpm=np.interp(t,(0,.19,.34,.61,1.1,seconds),(270,570,1430,1000,1350,2100))
        envelope=np.interp(t,(0,.12,.49,1.10,seconds),(0,.44,.86,.57,.0))
    phase=np.cumsum(rpm/60*3)*(math.tau/SR)
    exhaust=sum((.70**n)*np.sin(n*phase+.18*np.sin(phase/3)) for n in range(1,6))
    spool=np.sin(np.cumsum(1340+rpm*.20)*(math.tau/SR))*np.clip((rpm-2400)/5500,0,1)
    dirt=noise(len(t),75,1480)
    return (exhaust*.52+spool*.10+dirt*.34)*envelope


def mix(voice,output,timing):
    t=time(DURATION)
    score=np.zeros((len(t),2))
    sfx=np.zeros_like(score)
    room=noise(len(t),42,580)
    wavering=.55+.20*np.sin(t*1.7)+.14*np.sin(t*2.61+.4)
    held=np.interp(t,(0,1.9,3.,7.,10.,14.,17.,19.34,22.9,24),
                   (.83,.80,.64,.46,.56,.66,.82,.96,.86,0))
    for channel,side in ((0,-1),(1,1)):
        base=.060*np.sin(math.tau*36.708*t+.07*side)
        fifth=.034*np.sin(math.tau*55*t+.24*np.sin(t*1.16+side*.32))
        middle=.017*np.sin(math.tau*146.83*t+.61*np.sin(t*.91))
        rise=.012*np.sin(math.tau*220*t+.71*np.sin(t*1.32+side*.17))
        score[:,channel]=(base+fifth+middle+rise)*wavering*held+room*.022+noise(len(t),325,1890)*.012

    def cue(when,signal,gain,pan=0):
        i=round(when*SR)
        if i>=len(t):
            return
        signal=signal[:len(t)-i]
        sfx[i:i+len(signal)]+=signal[:,None]*gain*np.sqrt(np.array([1-pan,1+pan])/2)

    cue(0,percussion(.63,47,7,50,1860),.24)
    cue(.12,motor(1.73,False),.12,.19)
    for moment,gain in ((.35,.10),(.59,.18),(.83,.49),(.92,.14)):
        cue(moment,percussion(.28,89 if moment==.83 else 189,19,90,4300),gain,.28)
    cue(2.40,percussion(.36,119,24,113,6500),.48,.12)
    cue(2.411,percussion(.15,230,32,535,9500),.26,.17)
    for moment,pan in ((3.02,-.22),(4.16,.21),(5.26,.31)):
        w=time(.44)
        cue(moment,noise(len(w),240,2860)*np.sin(np.pi*w/w[-1])**2,.13,pan)
    for when in (8.66,9.04,9.48,9.80):
        w=time(.18)
        cue(when,noise(len(w),749,4890)*np.sin(np.pi*w/w[-1])**2,.14,.12)
    for when in (10.35,10.88):
        cue(when,percussion(.35,66,16,65,720),.19,-.21)
    for j,when in enumerate((11.70,12.18,12.90,13.18,13.43)):
        w=time(.15+j*.016)
        cue(when,noise(len(w),430+j*75,5900)*np.sin(np.pi*w/w[-1])**2,.14,.26)
    cue(timing["lines"][7]["start"]+.16,percussion(1.02,68,5,63,1930),.24,-.10)
    motor_noise=time(1.37)
    cue(15.81,noise(len(motor_noise),155,1250)*np.sin(np.pi*motor_noise/motor_noise[-1])**1.4,.18,.29)
    cue(16.95,percussion(.34,98,14,92,3250),.28,.28)
    cue(18.13,percussion(.22,238,24,628,6800),.25,-.16)
    cue(18.26,motor(1.19,False),.36,.06)
    cue(19.30,motor(4.70,True),.42,.10)
    road_time=time(4.70)
    cue(19.30,noise(len(road_time),108,3080)*np.sin(np.pi*road_time/road_time[-1])**.61,.19,-.20)
    cue(21.37,percussion(.36,87,11,73,1850),.12,-.14)
    cue(22.66,percussion(.46,76,9,64,2200),.15,.17)

    signal=shared.decode(voice,1)[:,0]
    signal=np.pad(signal[:len(t)],(0,max(0,len(t)-len(signal))))
    signal=sosfilt(butter(2,78,btype="highpass",fs=SR,output="sos"),signal)
    signal=np.tanh(shared.peak(signal,1.0))* .77
    envelope=sosfilt(butter(2,9,fs=SR,output="sos"),np.abs(signal))
    duck=1-np.clip(envelope*2.35,0,.56)
    tail=np.clip((DURATION-t)/.16,0,1)
    audio=np.tanh((signal[:,None]+(score*.90+sfx*.77)*duck[:,None]*tail[:,None])*1.07)*.92
    with wave.open(str(output),"wb") as f:
        f.setparams((2,2,SR,0,"NONE",""))
        f.writeframes((audio*32767).astype("<i2").tobytes())


def main():
    p=ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="mode",required=True)
    for mode,keys in (("conform",("raw","voice","timing")),("mix",("voice","output","timing"))):
        s=sub.add_parser(mode)
        for key in keys:
            s.add_argument(key,type=Path)
    a=p.parse_args()
    if a.mode=="conform":
        shared.conform(a.raw,a.voice,a.timing)
    else:
        mix(a.voice,a.output,json.loads(a.timing.read_text()))


if __name__=="__main__":
    main()
