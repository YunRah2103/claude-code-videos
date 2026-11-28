"""Mix an editable music and effects bed with optional user-provided narration."""
from argparse import ArgumentParser
import math
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(1,str(Path(__file__).resolve().parents[2]/"bmw-heated-seats"/"src"))
import sfx

DURATION=36
SR=sfx.SR


def decode(path,channels,tempo=1.):
    command=["ffmpeg","-v","error","-i",str(path),"-af",f"atempo={tempo}",
             "-ac",str(channels),"-ar",str(SR),"-f","f32le","-"]
    return np.frombuffer(subprocess.check_output(command),dtype="<f4").reshape(-1,channels)


def peak(signal,db):
    return signal*(10**(db/20)/max(np.max(np.abs(signal)),1e-6))


def accelerating_engine():
    t=sfx.T(9.)
    rng=np.random.default_rng(220)
    gear_times=(.0,1.16,2.38,4.01,6.12,9.)
    base=np.zeros_like(t)
    for i,(a,b) in enumerate(zip(gear_times,gear_times[1:])):
        mask=(t>=a)&(t<b)
        u=(t[mask]-a)/(b-a)
        base[mask]=np.interp(u,(0,.66,.94,1),(58+i*12,110+i*13,147+i*12,121+i*12))
    phase=np.cumsum(base)/SR*math.tau
    tone=sum((.68**k)*np.sin(phase*k+.20*np.sin(phase*.7)) for k in range(1,7))
    turbo=.34*np.sin(phase*5.7)*(1-np.exp(-t*.56))
    rush=sosfilt(butter(2,(140,1600),btype="bandpass",fs=SR,output="sos"),rng.normal(size=len(t)))
    throttle=.84+.16*np.sin(t*2.4)
    return sfx.fade((tone+turbo+.65*rush)*throttle,.20,.65)


def make_track(music,voice):
    size=round(DURATION*SR)
    bed=np.zeros((size,2))
    def cue(when,samples,gain,pan=0.):
        start=round(when*SR)
        samples=samples[:size-start]*gain
        bed[start:start+len(samples)]+=samples[:,None]*np.array((1-max(0,pan),1+min(0,pan)))
    cue(0.,sfx.boom(.50),.22)
    cue(.12,sfx.whoosh(.81),.54,-.32)
    cue(.45,sfx.fall(.51),.34,.22)
    cue(1.49,sfx.stamp(),.45,.07)
    cue(1.51,sfx.ding(834,.42),.21,.12)
    cue(2.87,sfx.whoosh(.42),.38)
    cue(3.13,sfx.confetti(),.19)
    cue(3.47,sfx.vroom(1.21),.26,-.22)
    cue(6.80,sfx.sparkle(),.46)
    cue(7.29,sfx.pop(),.31,.25)
    cue(8.86,sfx.whoosh(.40),.34)
    for i,t in enumerate((9.54,9.82,10.10,10.32,10.55,10.74)):
        cue(t,sfx.coin_clink(),.35,(i-2.5)*.22)
    cue(12.30,sfx.vroom(1.23),.20)
    cue(13.57,sfx.stamp(),.30)
    cue(13.70,sfx.ding(1109,.40),.25)
    cue(16.45,sfx.cha_ching(),.22,-.25)
    cue(16.90,sfx.confetti(),.21)
    cue(18.05,sfx.thump(.31),.18)
    cue(20.52,sfx.stamp(),.60)
    cue(20.62,sfx.confetti(),.24)
    cue(22.72,sfx.whoosh(.62),.37,-.20)
    cue(23.,accelerating_engine(),.19,-.10)
    cue(23.28,sfx.screech(.77),.43,-.14)
    cue(25.71,sfx.whoosh(.67),.43,.23)
    cue(28.52,sfx.whoosh(.74),.38,-.26)
    cue(28.60,sfx.ding(932,.67),.34)
    cue(31.87,sfx.poof(.39),.26)
    cue(32.20,sfx.confetti(),.22,-.21)
    cue(33.11,sfx.ding(740,.54),.31)
    track=decode(music,2)
    if len(track)<size:
        raise ValueError("Choose a music track that covers all 36 seconds.")
    track=peak(track[:size],-12.0)
    tail=round(.57*SR)
    track[-tail:]*=np.linspace(1,0,tail)[:,None]**1.5
    if voice is None:
        return np.tanh((bed+track)*1.10)*.91
    narr=decode(voice,1)[:,0]
    if len(narr)>size:
        raise ValueError("Align the narration to the 36-second cut before mixing.")
    narr=np.pad(narr,(0,size-len(narr)))
    narr=sosfilt(butter(2,75,btype="highpass",fs=SR,output="sos"),narr)
    narr=np.tanh(peak(narr,1.))* .76
    activity=sosfilt(butter(2,6,fs=SR,output="sos"),np.abs(narr))
    duck=1-np.clip(activity*2.0,0,.27)
    return np.tanh((bed*.68+track*duck[:,None]+narr[:,None])*1.11)*.91


def main():
    p=ArgumentParser(description=__doc__)
    for name in ("picture","music","output"):
        p.add_argument(name,type=Path)
    p.add_argument("--voice",type=Path)
    a=p.parse_args()
    track=make_track(a.music,a.voice).astype("<f4")
    args=["ffmpeg","-v","error","-y","-i",str(a.picture),"-f","f32le","-ar",str(SR),"-ac","2","-i","-",
          "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","256k","-movflags","+faststart",str(a.output)]
    subprocess.run(args,input=track.tobytes(),check=True)


if __name__=="__main__":
    main()
