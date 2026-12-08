"""Deterministic original YUB tension cue. No downloaded music or engine samples."""
from pathlib import Path
import argparse,wave
import numpy as np
from scipy.signal import butter,sosfilt
p=argparse.ArgumentParser();p.add_argument('output',type=Path);args=p.parse_args()
sr=48000;duration=29.1;t=np.arange(round(sr*duration))/sr;y=np.zeros((len(t),2))
for freq,amp,phase in [(146.832,.10,.2),(220.,.065,.8),(293.665,.035,2.),(311.127,.016,1.7)]:
    env=np.minimum(t/1.4,1)*np.minimum((duration-t)/1.2,1)
    tone=np.sin(2*np.pi*freq*t+.008*np.sin(2*np.pi*.23*t)+phase)+.24*np.sin(2*np.pi*2*freq*t+phase)
    for c in range(2):y[:,c]+=amp*env*tone*(.89+.11*np.sin(2*np.pi*(.071+c*.007)*t+c))
for st in np.arange(.2,24,.94):
    a=t-st;env=np.exp(-np.maximum(a,0)*9)*(a>=0)
    y[:,0]+=.037*env*np.sin(2*np.pi*440*a);y[:,1]+=.032*env*np.sin(2*np.pi*440*a+.06)
y*=np.where((t>10.45)&(t<10.92),.06,1)[:,None]
y*=np.clip((duration-t)/1.5,0,1)[:,None]
y=sosfilt(butter(2,3200,fs=sr,output='sos'),y,axis=0)
args.output.parent.mkdir(parents=True,exist_ok=True)
with wave.open(str(args.output),'wb') as w:
    w.setparams((2,2,sr,len(t),'NONE','not compressed'));w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
