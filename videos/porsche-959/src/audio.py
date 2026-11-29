"""Conform the shared Gemini narration to the cut and mix the YUB score and foley."""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfilt

ROOT=Path(__file__).resolve().parents[3]
EPISODE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(1,str(ROOT/"videos/bmw-heated-seats/src"))
sys.path.insert(2,str(ROOT/"videos/jaguar-xj220/src"))
from tools.yub_narration import RATE, align_lines, decoded, fit_clip, picture_duration, read_manifest, write_pcm
import sfx
from mix import accelerating_engine, decode, peak

DURATION=22.5
SR=sfx.SR
# Sentence ranges preserve the narrator's cadence. Captions use aligned word spans.
GROUPS=((0,2),(2,5),(5,7),(7,9),(9,12))


def conform(recording, output, captions_path):
    captions=read_manifest(EPISODE/"captions.json")["lines"]
    cuts=read_manifest(EPISODE/"narration.json")["lines"]
    spans=align_lines(recording,[line.get("alignment",line["text"]) for line in captions])
    source=decoded(recording,RATE)
    result=np.zeros(round(DURATION*RATE),dtype="<i2")
    for (a,b),cue in zip(GROUPS,cuts):
        begin,finish=spans[a][0],spans[b-1][1]
        offset=round(begin*RATE)
        original=source[offset*2:round(finish*RATE)*2]
        limit=cue["end"]-cue["start"]
        packed=fit_clip(original,limit-.05)
        audio=np.frombuffer(packed,dtype="<i2").copy()
        if not len(audio) or len(audio)>round(limit*RATE):
            raise ValueError(f"Gemini sentence could not fit cue at {cue['start']:.2f}s")
        # Ease edits without introducing a fade or an audible gap on the first word.
        edge=min(96,len(audio)//2)
        ramp=np.linspace(0,1,edge)
        audio[:edge]=(audio[:edge]*ramp).astype("<i2")
        audio[-edge:]=(audio[-edge:]*ramp[::-1]).astype("<i2")
        pos=round(cue["start"]*RATE)
        result[pos:pos+len(audio)]=audio
        ratio=len(packed)/len(original)
        for i in range(a,b):
            captions[i]["start"]=round(cue["start"]+(spans[i][0]-begin)*ratio,3)
            captions[i]["end"]=round(cue["start"]+(spans[i][1]-begin)*ratio,3)
        print(f"Narration cue {cue['start']:.2f}–{(pos+len(audio))/RATE:.2f}s",flush=True)
    write_pcm(output,result.tobytes())
    captions_path.write_text(json.dumps({"lines":captions},indent=2)+"\n")


def mix(picture,music,voice,output):
    size=round(picture_duration(picture)*SR)
    bed=np.zeros((size,2))
    def cue(t,samples,level,pan=0.):
        at=round(t*SR)
        if at<size:
            samples=samples[:size-at]
            bed[at:at+len(samples)]+=samples[:,None]*level*np.array([1-max(0,pan),1+min(0,pan)])

    cue(0.,sfx.vroom(.48),.11)
    cue(.27,sfx.stamp(),.18,.37)
    cue(.59,sfx.thump(.28),.29,.22)
    cue(.62,sfx.confetti(),.19,-.40)
    cue(1.43,sfx.whoosh(.27),.14,-.22)
    cue(3.,sfx.vroom(1.21),.14)
    cue(4.39,sfx.whoosh(.35),.24)
    cue(4.96,sfx.stamp(),.24,.16)
    cue(6.33,sfx.boom(.69),.09)
    for t in (8.18,8.64,9.14):
        cue(t,sfx.pop(),.18)
    cue(10.93,sfx.slide_down(.54),.20,-.19)
    for i,t in enumerate((12.00,12.37,12.72,13.16)):
        cue(t,sfx.stamp(),.22,(i-1.5)*.17)
    cue(13.23,sfx.ding(840,.69),.18)
    cue(13.79,sfx.whoosh(.56),.20,.34)
    cue(15.22,accelerating_engine(),.105,-.15)
    cue(15.58,sfx.screech(.66),.23)
    cue(17.41,sfx.whoosh(.54),.22,.29)
    cue(19.24,sfx.confetti(),.17)
    cue(20.22,sfx.fall(.50),.18,-.22)
    cue(20.97,sfx.thump(.3),.17,-.14)

    instrumental=peak(decode(music,2)[:size],-15.)
    narrator=decode(voice,1)[:size,0]
    narrator=np.pad(narrator,(0,size-len(narrator)))
    narrator=sosfilt(butter(2,75,btype="highpass",fs=SR,output="sos"),narrator)
    narrator=np.tanh(peak(narrator,.9))*.82
    activity=sosfilt(butter(2,6,fs=SR,output="sos"),np.abs(narrator))
    duck=1-np.clip(activity*2.9,0,.47)
    end=round(.17*SR)
    tail=np.linspace(1,0,end)[:,None]
    bed[-end:]*=tail
    instrumental[-end:]*=tail
    audio=(np.tanh((bed*.76+instrumental*duck[:,None]+narrator[:,None])*1.16)*.92).astype("<f4")
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(picture),"-f","f32le",
        "-ar",str(SR),"-ac","2","-i","-","-map","0:v:0","-map","1:a:0","-c:v","copy",
        "-c:a","aac","-b:a","256k","-movflags","+faststart",str(output)],input=audio.tobytes(),check=True)


def main():
    p=ArgumentParser(description=__doc__)
    modes=p.add_subparsers(dest="mode",required=True)
    paths={"conform":("recording","voice","captions"),"mix":("picture","music","voice","output")}
    for mode,arguments in paths.items():
        child=modes.add_parser(mode)
        for arg in arguments:
            child.add_argument(arg,type=Path)
    a=p.parse_args()
    if a.mode=="conform":
        conform(a.recording,a.voice,a.captions)
    else:
        mix(a.picture,a.music,a.voice,a.output)


if __name__=="__main__":
    main()
