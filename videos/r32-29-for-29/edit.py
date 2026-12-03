"""Finish two cuts from one picture edit and one continuous Orus performance."""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from tools.yub_narration import placed_recording, decoded, align_lines

RATE = 48000
DURATION = 20
TICKS = np.linspace(5,16,29)

def caption_file(path, voice):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Title,DejaVu Sans,94,&H00FFFFFF,&H00FFFFFF,&H001A1713,&H90000000,-1,0,0,0,100,100,-2,0,1,3,1,7,74,100,266,1
Style: Line,DejaVu Sans,55,&H00FFFFFF,&H00FFFFFF,&H001A1713,&H90000000,-1,0,0,0,100,100,0,0,1,3,1,2,75,128,370,1
Style: Label,DejaVu Sans,35,&H0095E6FF,&H00FFFFFF,&H001A1713,&H90000000,-1,0,0,0,100,100,1,0,1,2,1,7,78,90,201,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    events = []
    def stamp(t):
        n = round(t*100)
        return f"0:00:{n//100:02d}.{n%100:02d}"
    def add(start,end,style,text):
        events.append(f"Dialogue: 0,{stamp(start)},{stamp(end)},{style},,0,0,0,,{text}\n")
    add(0,3,"Title",r"29 RACES.\NZERO LOSSES.")
    add(.5,3,"Label","JAPAN • GROUP A")
    add(3,5,"Label","1990  /  DEBUT")
    add(3,5,"Title",r"SKYLINE\NGT-R R32")
    add(5,16,"Label","JAPAN  /  GROUP A WINS")
    for i,(start,end) in enumerate(zip(TICKS,TICKS[1:])):
        add(start,end,"Title",f"{i+1:02d} / 29")
    add(16,20,"Title",r"{\fs145}29 / 29")
    add(16,20,"Label","1990 – 1993  /  FINAL RECORD")
    captions = [
        (0,1.6,"Imagine winning every race"),(1.6,3,"for four straight seasons."),
        (3,4.8,"In 1990, Nissan unleashed"),(4.8,5.9,"the R32 GT-R on Japan’s"),(5.9,7,"touring car championship."),
        (7,8,"Twin turbos."),(8,9.2,"Four-wheel drive."),(9.2,11.5,"And the wins just kept coming."),
        (11.5,12.8,"Different drivers."),(12.8,14,"Different teams."),(14,16,"Same result."),
        (16,17.4,"Twenty-nine rounds."),(17.4,18.7,"Twenty-nine wins."),(18.7,20,"Not one loss.")]
    words = [line[2] for line in captions]
    spoken = [w.replace("1990","nineteen ninety").replace("R32 GT-R","R thirty two G T R") for w in words]
    spans = align_lines(voice, spoken)
    for (a,b),w in zip(spans,words):
        add(a,min(b,20),"Line",w)
    add(0,20,"Label",r"{\an1\pos(76,1790)\fs30}YUB  /  ILLUSTRATIVE RECONSTRUCTION")
    for a,b,yr in [(5,TICKS[6],"1990"),(TICKS[6],TICKS[12],"1991"),(TICKS[12],TICKS[20],"1992"),(TICKS[20],16,"1993")]:
        add(a,b,"Label",r"{\pos(80,420)}"+yr)
    path.write_text(header+"".join(events))

def mixes(voice,out):
    t = np.arange(RATE*DURATION)/RATE
    rng = np.random.default_rng(2600)
    noise = rng.normal(size=t.size)
    wet = sosfilt(butter(3,[650,4200],fs=RATE,btype="bandpass",output="sos"),noise)
    gear = np.array([0,1.26,4.7,7.9,10.1,13.5,16.2,18.5,20])
    rpm = np.interp(t,np.ravel(np.column_stack((gear[:-1],gear[1:]-.075))),
                    np.tile([3700,6950],len(gear)-1))
    firing = 2*np.pi*np.cumsum(rpm/20)/RATE  # six cylinders, four strokes
    motor = sum(np.sin(k*firing+.16*k)*a for k,a in [(1,.58),(2,.26),(3,.15),(4,.08),(6,.035)])
    motion = .52+.55*np.exp(-((t-.53)/.45)**2)+.37*np.exp(-((t-18.9)/.8)**2)
    turbo = np.sin(2*np.pi*np.cumsum(800+rpm*.18)/RATE)
    motor = motion*(.19*motor+.014*turbo)+.036*wet
    for shift in gear[1:-1]:
        motor += .13*wet*np.exp(-((t-shift)/.075)**2)
    for tick in TICKS:
        dt = np.maximum(0,t-tick)
        motor += .061*(t>=tick)*np.exp(-dt/.022)*np.sin(2*np.pi*1320*dt)
    stems = np.frombuffer(decoded(voice,RATE),dtype="<i2").astype(float)/32768
    stems = np.pad(stems,(0,max(0,len(t)-len(stems))))[:len(t)]
    envelope = sosfilt(butter(2,5,fs=RATE,output="sos"),np.abs(stems))
    duck = 1-.65*np.clip(envelope/.045,0,1)
    base = stems*.81 + motor*duck
    beat = t*2.0
    note = np.array([110,130.81,146.83,98])[np.floor(beat/4).astype(int)%4]
    phase = 2*np.pi*np.cumsum(note)/RATE
    bed = (.27*np.sin(phase)+.13*np.sin(phase*1.5)+.07*np.sin(phase*2))*np.exp(-2*(beat%1))
    bed += .22*np.sin(2*np.pi*(44*t+1.4*(1-np.exp(-40*(t%.5)))))*np.exp(-16*(t%.5))
    fade = np.clip((20-t)/.25,0,1)
    for label,signal in [("TikTok-clean",base),("Shorts-scored",base+.15*bed*duck)]:
        write(out/f"{label}.wav",RATE,np.int16(np.clip(signal*fade,-1,1)*32767))

def audio_assets(raw,out):
    out.mkdir(parents=True,exist_ok=True)
    script=json.loads((HERE/"narration.json").read_text())
    script["lines"][1]["alignment"]="In nineteen ninety Nissan unleashed the R thirty two G T R on Japan's touring car championship"
    voice=out/"aligned.wav"
    placed_recording(raw,script,DURATION,voice)
    mixes(voice,out)
    ass=out/"titles.ass"
    caption_file(ass,voice)

def mastering_filter(source):
    """Measure the original WAV before encoding, preserving headroom for AAC."""
    base = "loudnorm=I=-13.5:TP=-2:LRA=7"
    probe = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", "-i", str(source), "-af",
         base + ":print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    ).stderr
    start, end = probe.rfind("{"), probe.rfind("}")
    if start < 0 or end < start:
        raise ValueError(f"Loudness measurement missing for {source.name}")
    measures = json.loads(probe[start:end + 1])
    keys = {"measured_I": "input_i", "measured_LRA": "input_lra",
            "measured_TP": "input_tp", "measured_thresh": "input_thresh",
            "offset": "target_offset"}
    values = {key: float(measures[field]) for key, field in keys.items()}
    if not all(math.isfinite(value) for value in values.values()):
        raise ValueError(f"Non-finite loudness measurement for {source.name}")
    print(f"{source.name}: {values['measured_I']:.2f} LUFS, {values['measured_TP']:.2f} dBTP before mastering", flush=True)
    return base + "".join(f":{key}={value:.2f}" for key, value in values.items()) + ":linear=true"

def finish(picture,out):
    ass=out/"titles.ass"
    # Add the championship winners as context for the changing years.
    display = ass.read_text()
    for year,driver in [(1990,"HOSHINO"),(1991,"HASEMI"),(1992,"HASEMI"),(1993,"KAGEYAMA")]:
        display=display.replace("420)}"+str(year)+"\n","420)}"+f"{year}  /  CHAMPION  {driver}\n")
    ass=out/"final-titles.ass"
    ass.write_text(display)
    grade="curves=master=0/0.008 0.18/0.147 0.48/0.46 0.80/0.835 1/0.985,eq=saturation=1.12,vignette=PI/7"
    titled=out/"titled.mp4"
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",str(picture),"-vf",f"{grade},ass={ass}","-an","-c:v","libx264","-crf","16","-pix_fmt","yuv420p",str(titled)],check=True)
    for label in ("TikTok-clean","Shorts-scored"):
        subprocess.run(["ffmpeg","-loglevel","error","-y","-i",str(titled),"-i",str(out/f"{label}.wav"),"-map","0:v","-map","1:a","-c:v","copy","-af",mastering_filter(out/f"{label}.wav"),"-ar","48000","-c:a","aac","-b:a","256k","-movflags","+faststart",str(out/f"Yub-008-R32-{label}.mp4")],check=True)
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="mode",required=True)
    audio = sub.add_parser("audio")
    audio.add_argument("raw",type=Path)
    video = sub.add_parser("finish")
    video.add_argument("picture",type=Path)
    for command in (audio,video):
        command.add_argument("out",type=Path)
    args=parser.parse_args()
    if args.mode=="audio":
        audio_assets(args.raw,args.out)
    else:
        finish(args.picture,args.out)
