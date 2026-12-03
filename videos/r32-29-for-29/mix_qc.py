"""Measure the mixed speech margin over effects and score from the aligned stems."""
from pathlib import Path
import json
import subprocess
import sys

import numpy as np

def pcm(path):
    data=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-ac","1","-ar","48000","-f","f32le","-"])
    return np.frombuffer(data,dtype="<f4").astype(float)

def rms(samples):
    return np.sqrt(np.mean(samples*samples,axis=1))

assets=Path(sys.argv[1])
voice=pcm(assets/"aligned.wav")*.81
voice*=np.clip((20-np.arange(len(voice))/48000)/.25,0,1)
speech=rms(voice.reshape(-1,4800))
results={}
for label in ("TikTok-clean","Shorts-scored"):
    mix=pcm(assets/f"{label}.wav")
    assert len(mix)==len(voice)==960000
    bed=rms((mix-voice).reshape(-1,4800))
    margins=20*np.log10(np.maximum(speech,1e-8)/np.maximum(bed,1e-8))
    sections=[]
    for start,end in ((0,3),(3,7),(7,11.5),(11.5,16),(16,20)):
        region=np.arange(len(speech))/10
        active=(region>=start)&(region<end)&(speech>10**(-32/20))
        assert np.any(active)
        sections.append(round(float(np.median(margins[active])),2))
    results[label]={"median_speech_over_bed_db_per_line":sections,"min_line_db":min(sections)}
print(json.dumps(results))
Path(sys.argv[2]).write_text(json.dumps(results,indent=2)+"\n")
