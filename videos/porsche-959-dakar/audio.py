"""Conform the single Gemini take and score the rally sequence."""

from argparse import ArgumentParser
import importlib
from pathlib import Path
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

EPISODE = Path(__file__).resolve().parent
sys.path.insert(0, str(EPISODE.parents[1]))
from tools.yub_narration import placed_recording, read_manifest

cinematic = importlib.import_module("videos.porsche-959-cinematic.audio")
SR = cinematic.SR
DURATION = 23.0


def mix(voice, output, music=None):
    t = cinematic.time(DURATION)
    rng = np.random.default_rng(599)
    score = np.zeros((len(t),2))
    fx = np.zeros_like(score)

    def lay(track, when, signal, gain, pan=0):
        offset = round(when*SR)
        signal = signal[:len(t)-offset]
        track[offset:offset+len(signal)] += signal[:,None]*gain*np.sqrt(
            np.array([1-pan,1+pan])/2)

    def wind(length, low, high):
        return sosfilt(butter(3,(low,high),fs=SR,btype="bandpass",output="sos"),
                       rng.standard_normal(round(length*SR)))

    # Tight percussion rebuilds under the 1986 setup and drops under the punchline.
    pulse = np.interp(t,(0,2.75,3.08,6.8,8.18,11.75,12,17.6,19.02,19.26,22.2,23),
                      (.87,.8,.14,.16,.53,.79,1,.84,.62,.25,.25,.46))
    if music is None:
        for channel, side in enumerate((-1,1)):
            sub = .060*np.sin(2*np.pi*41.2*t+.07*side)
            fifth = .030*np.sin(2*np.pi*61.7*t+.24*np.sin(1.1*t+side*.16))
            high = .019*np.sin(2*np.pi*123.45*t+.7*np.sin(.78*t+side*.3))
            score[:,channel] = (sub+fifth+high+wind(DURATION,190,1700)*.022)*pulse
        for hit in np.arange(7.22,18.12,.375):
            accent = 1 if round((hit-7.22)/.375)%4==0 else .43
            lay(score,float(hit),cinematic.percussion(.34,54,13,82,610),.21*accent)
            lay(score,float(hit+.15),cinematic.percussion(.14,174,32,720,7100),.075*accent,.18)
    else:
        # The supplied track's first results hit peaks at 12.12s. Keep the
        # natural tempo and put it on the first placing, with room for the voice.
        recording = cinematic.shared.decode(music,2)
        start = round(.020*SR)
        score = recording[start:start+len(t)]
        if len(score) != len(t):
            raise ValueError("The supplied bed is shorter than the finished cut.")
        score = sosfilt(butter(2,45,fs=SR,btype="highpass",output="sos"),score,axis=0)
        score = sosfilt(butter(2,6100,fs=SR,btype="lowpass",output="sos"),score,axis=0)
        level = np.interp(t,(0,.08,2.86,3.10,6.80,7.10,11.84,12.10,17.8,18.06,
                             19.02,19.24,21.80,22.80,23.0),
                             (0,.76,.67,.34,.34,.65,.93,1,.82,.97,.76,.35,.35,.66,0))
        score = cinematic.shared.peak(score,-11.5)*level[:,None]
    for start,length,pan,gain in ((0,3,-.16,.39),(9.48,2.52,.22,.27),
                                 (12,3.18,-.15,.43),(15,2.96,.21,.33),(18,5,.02,.27)):
        w = cinematic.time(length)
        envelope = np.minimum(1,w*8)*np.minimum(1,(length-w)*5)
        lay(fx,start,cinematic.motor(max(length,4.74),True)[:round(length*SR)]*envelope,gain,pan)
        lay(fx,start,wind(length,148,5100)*envelope,gain*.37,-pan)
    lay(fx,3.02,cinematic.percussion(.7,41,8,70,1500),.24)
    w = cinematic.time(4)
    lay(fx,3,wind(4,81,1380)*np.sin(np.pi*w/4)**.7,.23,-.16)
    for start,pitch,pan in ((7.18,152,.32),(7.6,220,.33),(8.18,171,.28),(9.34,240,-.09)):
        lay(fx,start,cinematic.percussion(.21,pitch,25,920,9400),.20,pan)
    for start,pitch,gain in ((0,49,.25),(12,60,.31),(13.03,81,.19),
                             (13.52,86,.16),(14.13,104,.16),(18,54,.25),(22.68,48,.29)):
        lay(fx,start,cinematic.percussion(.33,pitch,14,75,2300),gain)
    narrator = cinematic.shared.decode(voice,1)[:,0]
    narrator = np.pad(narrator[:len(t)],(0,max(0,len(t)-len(narrator))))
    narrator = sosfilt(butter(2,76,fs=SR,btype="highpass",output="sos"),narrator)
    narrator = np.tanh(cinematic.shared.peak(narrator,1.0))*.83
    activity = sosfilt(butter(2,9,fs=SR,output="sos"),np.abs(narrator))
    duck = 1-np.clip(activity*2.5,0,.55)
    tail = np.clip((DURATION-t)/.045,0,1)
    stereo = np.tanh((narrator[:,None]+(score*.93+fx*.81)*duck[:,None]*tail[:,None])*1.03)*.92
    with wave.open(str(output),"wb") as dest:
        dest.setparams((2,2,SR,0,"NONE",""))
        dest.writeframes((stereo*32767).astype("<i2").tobytes())


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for path in ("recording","voice","soundtrack"):
        parser.add_argument(path,type=Path)
    parser.add_argument("--music",type=Path)
    args = parser.parse_args()
    placed_recording(args.recording,read_manifest(EPISODE/"narration.json"),DURATION,args.voice)
    mix(args.voice,args.soundtrack,args.music)
