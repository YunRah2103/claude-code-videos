"""YUB 009 overlays, original V12 and Roofline Pulse; three separate deliverables."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from tools.yub_narration import align_lines, decoded, placed_recording
spec=importlib.util.spec_from_file_location("yub008_editor",HERE.parent/"r32-29-for-29/edit.py")
editor=importlib.util.module_from_spec(spec)
spec.loader.exec_module(editor)
STEM="Yub-009-Countach-Periscopio"
RATE=48000
PHRASES=[
    "That's not a dent","in this Lamborghini's roof.","Look at the channel","down the middle.",
    "Lamborghini designed it","for the rear-view mirror,","to help the driver see","past that wedge-shaped body.",
    "It even gave the early Countach","its nickname:","Periscopio."]
HEADER="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Head,Open Sans,95,&H00FFFFFF,&H00FFFFFF,&H00201B16,&H99000000,-1,0,0,0,100,100,-2,0,1,3,1,7,72,115,232,1
Style: Sub,Open Sans,55,&H00FFFFFF,&H00FFFFFF,&H00191410,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,2,65,120,355,1
Style: Tag,Open Sans,38,&H00F4F6F8,&H00FFFFFF,&H001A1715,&H80000000,-1,0,0,0,100,100,1,0,1,3,1,7,75,115,181,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
def stamp(s):
    n=round(100*s)
    return f"0:00:{n//100:02d}.{n%100:02d}"

def titles(path,spans):
    lines=[HEADER]
    def add(a,b,style,words):
        lines.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},{style},,0,0,0,,{words}\n")
    add(0,2.8,"Tag","LAMBORGHINI   /   LP400")
    add(0,2.8,"Head",r"WHY IS THE\NROOF DENTED?")
    add(2.8,7,"Tag","ROOF CHANNEL")
    add(4.1,7,"Head",r"{\fs68}DESIGNED FOR\NREAR VISIBILITY")
    add(7.35,11.9,"Tag","HIGH REAR DECK")
    add(14.7,18,"Head",r"{\fs96}PERISCOPIO")
    add(14.7,18,"Tag","COUNTACH LP400")
    coords=json.loads((HERE/"marker.json").read_text())
    for key,(x,y) in coords.items():
        f=int(key)
        if not (85<=f<203 or 224<=f<347):
            continue
        # Screen-space leader tracks a measured surface point, without optical-path simulation.
        end_x=x+114
        end_y=y-62
        marker=rf"{{\an7\pos(0,0)\bord1\shad0\1c&HFFFFFF&\3c&H382D20&\p1}}m {x} {y} l {x+3} {y+3} {end_x} {end_y+3} {end_x+36} {end_y+3} {end_x+36} {end_y} {end_x} {end_y}"
        add(f/30,(f+1)/30,"Tag",marker)
    for (a,b),words in zip(spans,PHRASES):
        add(a,min(b,18),"Sub",words)
    path.write_text("".join(lines))

def audio_assets(raw,out):
    out.mkdir(parents=True,exist_ok=True)
    voice=out/"aligned.wav"
    placed_recording(raw,json.loads((HERE/"narration.json").read_text()),18,voice)
    spoken=[p.replace("Countach","count touch").replace("Periscopio","perry scope ee oh") for p in PHRASES]
    titles(out/"titles.ass",align_lines(voice,spoken))
    t=np.arange(18*RATE)/RATE
    v=np.frombuffer(decoded(voice,RATE),dtype="<i2").astype(float)/32768
    rpm=np.interp(t,[0,1.5,3.1,7,12.5,14.9,17.98],[1650,2000,1120,1250,1400,2870,2050])
    phase=np.cumsum(rpm/10)*2*np.pi/RATE
    noise=np.random.default_rng(400).normal(size=t.size)
    air=sosfilt(butter(2,[95,1000],fs=RATE,btype="bandpass",output="sos"),noise)
    engine=.115*np.sin(phase)+.057*np.sin(2*phase+.2)+.026*np.sin(3*phase)
    engine+=.17*np.r_[np.zeros(2200),engine[:-2200]]
    duck=1-.64*np.clip(sosfilt(butter(2,5,fs=RATE,output="sos"),np.abs(v))/.05,0,1)
    dry=.84*v+duck*(engine+.026*air)
    # Original sustained low fifth, filtered pulse and two struck reveal accents.
    beat=t/.75
    note=np.interp(t,[0,2.8,7,12.5,14.7,18],[55,55,65.406,55,73.416,55])
    oscillator=2*np.pi*np.cumsum(note)/RATE
    bed=(.26*np.sin(oscillator)+.14*np.sin(1.5*oscillator))*(.37+.63*np.exp(-3*(beat%1)))
    for moment in (1.5,2.8,14.7):
        dt=np.maximum(0,t-moment)
        bed+=(t>=moment)*.19*np.sin(2*np.pi*220*dt)*np.exp(-dt*4)
    fade=np.minimum(1,(18-t)/.12)
    for name,signal in [("No-music",dry),("Shorts-scored",dry+.15*duck*bed)]:
        write(out/f"{name}.wav",RATE,(32767*np.clip(signal*fade,-1,1)).astype("<i2"))

def finish(picture,out):
    titles_file=out/"final-titles.ass"
    titles_file.write_bytes((out/"titles.ass").read_bytes())
    titled=out/"titled.mp4"
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(picture),"-vf",f"ass={titles_file}","-an","-c:v","libx264","-crf","16","-pix_fmt","yuv420p",str(titled)],check=True)
    for name in ("No-music","Shorts-scored","TikTok-scored"):
        source=out/("Shorts-scored.wav" if name=="TikTok-scored" else name+".wav")
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(titled),"-i",str(source),"-map","0:v","-map","1:a","-c:v","copy","-af",editor.mastering_filter(source),"-c:a","aac","-b:a","256k","-ar","48000","-metadata",f"title=Countach LP400 | {name}","-movflags","+faststart",str(out/f"{STEM}-{name}.mp4")],check=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=("audio","finish"))
    parser.add_argument("source",type=Path)
    parser.add_argument("out",type=Path)
    a=parser.parse_args()
    (audio_assets if a.mode=="audio" else finish)(a.source,a.out)
