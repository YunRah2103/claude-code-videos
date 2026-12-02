"""Finish YUB 007 with original V12 synthesis, original score and speech captions."""
import argparse
import json
from pathlib import Path
import subprocess
import wave
import numpy as np
from scipy.signal import butter, sosfilt

FPS=30
FRAMES=624
DURATION=FRAMES/FPS
RATE=48000


def run(*args):
    subprocess.run([str(a) for a in args],check=True)


def stamp(seconds):
    n=round(seconds*100)
    return f'{n//360000}:{n//6000%60:02d}:{n//100%60:02d}.{n%100:02d}'


def captions(path):
    header='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Open Sans,65,&H00FFFFFF,&H00FFFFFF,&H00131313,&H50000000,-1,0,0,0,100,100,0,0,1,2.5,1,2,90,170,345,1
Style: Display,Open Sans,112,&H00FFFFFF,&H00FFFFFF,&H00131313,&H00000000,-1,0,0,0,100,100,-1,0,1,1.7,1,7,84,165,255,1
Style: Small,Open Sans,34,&H00E3E3E3,&H00FFFFFF,&H00202020,&H00000000,0,0,0,0,100,100,1,0,1,1,0,7,85,150,185,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    events=[]
    def add(a,b,style,words):
        events.append(f'Dialogue: 0,{stamp(a)},{stamp(b)},{style},,0,0,0,,{words}\n')
    add(0,.8,'Display',r'{\fs104}McLAREN\NUNLEASHED.')
    add(.8,2,'Display',r'{\fs100}HELD BACK\NBY SOFTWARE.')
    add(2,3.4,'Small','XP5  /  EHRA-LESSIEN  /  1998')
    add(4.9,7.8,'Small','CINEMATIC RECONSTRUCTION')
    add(5.05,7.8,'Display',r'{\fs87}7,500 RPM →\N{\fs119}8,300 RPM')
    add(10.29,12.95,'Display',r'{\fs142}8,300{\fs72} RPM')
    # Native 30 FPS typography: short rises settle on the true named milestones.
    for first,last,number in [(13.05,13.83,'200'),(13.83,14.64,'220'),(14.64,15.93,'240')]:
        add(first,last,'Display',r'{\move(84,298,84,265,0,110)\fs188}'+number+r'{\fs74} MPH')
    add(15.93,20.8,'Display',r'{\fs151}240.1{\fs65} MPH\N{\fs75}WORLD RECORD')
    add(15.93,20.8,'Small',r'{\pos(88,510)}1998  /  TWO-WAY AVERAGE')
    cues=[
        (0,2.28,r'McLaren built a car\Nso fast,'),(2.31,3.72,r'its own engine\Nlimiter'),(3.72,4.71,'held it back.'),
        (4.96,6.25,'So in 1998,'),(6.42,7.69,'they raised the limit.'),
        (7.88,9.8,r'Andy Wallace\Npushed its V12'),(9.93,12.8,'to 8,300 RPM.'),
        (15.93,17.45,'A new world record.'),(17.68,19.8,r"And it didn't need\Na single turbo."),
    ]
    for a,b,words in cues:add(a,b,'Caption',words)
    path.write_text(header+''.join(events))


def soundtrack(voice,out):
    t=np.arange(round(DURATION*RATE))/RATE
    rng=np.random.default_rng(19980331)
    rpm=np.interp(t,
        [0,.4,2,4.7,4.9,7.7,7.8,8.4,8.5,11.15,11.23,11.3,13,13.05,13.83,14.64,15.93,17.68,20.8],
        [6500,7000,7500,7500,1200,1400,5400,7200,5700,7900,6400,7000,8300,6917,7608,8300,8300,8300,8100])
    # Match the animated instruments exactly during their two visible macro shots.
    for left,right,low,high in [(2,3.4,7000,7500),(11.3,13,7000,8300)]:
        mask=(t>=left)&(t<right)
        rpm[mask]=low+(high-low)*(t[mask]-left)/(right-left)
    doppler=np.ones_like(t)
    distance_gain=np.ones_like(t)
    for left,right,closest,speed,offset in [(0,.8,.36,75,3.6),(13,418/30,13.45,89.408,3.1)]:
        mask=(t>=left)&(t<right)
        along=speed*(t[mask]-closest)
        distance=np.sqrt(offset**2+along**2)
        doppler[mask]=1/(1+speed*along/distance/343)
        distance_gain[mask]=np.minimum(1,5/distance)
    phase=np.cumsum(rpm/10*doppler)/RATE*2*np.pi
    engine=np.zeros_like(t)
    for h in range(1,12):
        engine+=np.sin(h*phase+.12*np.sin(phase*.5))/(h**1.27)
    engine+=.18*np.sin(phase*.5)+.07*np.sin(phase*.25)
    engine=np.tanh(engine*1.2)
    engine=sosfilt(butter(2,4300,fs=RATE,output='sos'),engine)
    gain=np.interp(t,[0,.6,1.8,4.9,7.7,8,15.7,17.5,19.8,20.8],[.24,.23,.14,.02,.02,.16,.24,.15,.32,.32])
    gain*=distance_gain
    # Brief throttle lifts on gear changes, with short mechanical clacks.
    mechanical=np.zeros_like(t)
    for at in (.35,8.45,11.23):
        env=np.exp(-np.maximum(t-at,0)*55)*(t>=at)
        gain*=1-.65*np.exp(-((t-at)/.055)**2)
        mechanical+=env*(rng.normal(0,.03,len(t))+np.sin(2*np.pi*170*t)*.03)
    wind=sosfilt(butter(2,[100,4200],btype='bandpass',fs=RATE,output='sos'),rng.normal(0,1,len(t)))
    wind*=np.interp(t,[0,4.9,7.7,15.7,20.8],[.022,.003,.003,.045,.04])
    tyre=sosfilt(butter(2,[300,1400],btype='bandpass',fs=RATE,output='sos'),rng.normal(0,1,len(t)))
    tyre*=.008*np.interp(t,[0,4.9,7.7,7.8,DURATION],[1,0,0,.8,1])
    # Original restrained pulse score, with a dropout for the final V12 payoff.
    score=np.zeros_like(t)
    for beat in np.arange(0,DURATION,.42):
        env=np.exp(-np.maximum(t-beat,0)*11)*(t>=beat)
        score+=.055*env*np.sin(2*np.pi*55*t)
    for f in [55,82.4069,110,164.8138]:
        score+=.010*np.sin(2*np.pi*f*t)*np.minimum(t/15,1)
    score*=np.interp(t,[0,12,15.3,15.8,17.6,19.8,20.8],[.4,1,.7,.12,.3,0,0])
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(voice),'-af','highpass=f=75,acompressor=threshold=0.12:ratio=3:attack=6:release=90:makeup=2','-f','f32le','-ac','1','-ar',str(RATE),'-'])
    narration=np.frombuffer(raw,np.float32).astype(np.float64)
    narration=np.pad(narration,(0,max(0,len(t)-len(narration))))[:len(t)]
    speech_peak=np.max(np.abs(narration))
    if speech_peak<.001:raise ValueError('Narration is silent')
    narration*=.72/speech_peak
    envelope=sosfilt(butter(1,8,fs=RATE,output='sos'),np.abs(narration))
    activity=np.clip(envelope/.025,0,1)
    duck=1-.78*activity
    bed=(engine*gain+wind+tyre+mechanical)*duck+score*(1-.35*activity)
    mix=np.column_stack([narration+bed,narration+np.roll(bed,13)])
    mix*=min(1,.89/np.max(np.abs(mix)))
    mix[-480:]*=np.linspace(1,0,480)[:,None]
    with wave.open(str(out),'wb') as wav:
        wav.setparams((2,2,RATE,0,'NONE','not compressed'))
        wav.writeframes((mix*32767).astype('<i2').tobytes())


def encode(frames,picture):
    run('ffmpeg','-v','error','-y','-framerate',FPS,'-start_number',0,'-i',str(frames/'%04d.png'),'-frames:v',FRAMES,'-c:v','libx264','-crf',17,'-preset','medium','-pix_fmt','yuv420p',picture)


def finish(picture,voice,out):
    out.parent.mkdir(parents=True,exist_ok=True)
    ass=out.parent/'titles.ass'
    sound=out.parent/'mix.wav'
    captions(ass)
    soundtrack(voice,sound)
    run('ffmpeg','-v','error','-y','-i',picture,'-i',sound,'-vf',f'ass={ass}',
        '-af','loudnorm=I=-14:TP=-1.5:LRA=7','-c:v','libx264','-crf',17,'-preset','medium',
        '-pix_fmt','yuv420p','-c:a','aac','-b:a','320k','-ar',48000,'-movflags','+faststart','-t',DURATION,out)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('encode');a.add_argument('frames',type=Path);a.add_argument('picture',type=Path)
    a=sub.add_parser('finish');a.add_argument('picture',type=Path);a.add_argument('voice',type=Path);a.add_argument('out',type=Path)
    args=p.parse_args()
    if args.command=='encode':encode(args.frames,args.picture)
    else:finish(args.picture,args.voice,args.out)
