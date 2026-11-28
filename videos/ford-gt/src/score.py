"""Original swung jazz-rock instrumental for Ford GT."""
import ctypes as C
import math
from pathlib import Path
import wave
import numpy as np

F=C.CDLL("libfluidsynth.so.3")
def sig(name, result, *args):
    f=getattr(F,name); f.restype=result; f.argtypes=args; return f

P=C.c_void_p
I=C.c_int
F64=C.c_double
S=C.c_char_p
settings=sig("new_fluid_settings",P)()
option=sig("fluid_settings_setnum",I,P,S,F64)
option(settings,b"synth.sample-rate",48000.)
option(settings,b"synth.gain",.54)
synth=sig("new_fluid_synth",P,P)(settings)
sf=sig("fluid_synth_sfload",I,P,S,I)(synth,b"/usr/share/sounds/sf2/TimGM6mb.sf2",1)
assert sf>=0
program=sig("fluid_synth_program_select",I,P,I,I,I,I)
cc=sig("fluid_synth_cc",I,P,I,I,I)
for c,patch,pan,vol in ((0,5,49,87),(1,28,78,79),(2,34,64,104),(3,11,36,59),(4,61,69,62),(9,0,64,98)):
    program(synth,c,sf,128 if c==9 else 0,patch)
    cc(synth,c,10,pan)
    cc(synth,c,7,vol)
    cc(synth,c,91,26 if c!=9 else 12)

play=sig("fluid_synth_noteon",I,P,I,I,I)
stop=sig("fluid_synth_noteoff",I,P,I,I)
render=sig("fluid_synth_write_float",I,P,I,P,I,I,P,I,I)
SR=48000
tempo=126
quarter=60/tempo
events=[]
def note(beat,c,pitch,velocity,length):
    pitch = pitch + (3 if c!=9 else 0)
    events.append((max(0,round(beat*quarter*SR)),1,c,pitch,velocity))
    events.append((max(0,round((beat+length)*quarter*SR)),0,c,pitch,0))

chords=[
    (45,(55,59,60,64,71)), (38,(54,57,60,64,69)), (43,(55,59,62,66,69)), (40,(55,59,62,65,68)),
    (45,(55,59,60,64,71)), (38,(54,57,60,64,69)), (43,(55,59,62,66,69)), (40,(55,59,62,65,68)),
    (41,(53,57,60,64,67)), (42,(54,57,60,64,69)), (43,(55,59,60,64,69)), (40,(55,59,62,65,68)),
    (45,(55,59,60,64,71)), (38,(54,57,60,64,69)), (43,(55,59,62,66,69)), (40,(55,59,62,65,68)),
    (41,(53,57,60,64,67)), (38,(54,57,60,64,69)), (40,(55,59,62,65,68)), (45,(55,59,60,64,71)),
]
rng=np.random.default_rng(11)
for bar,(bass,chord) in enumerate(chords):
    b=bar*4
    next_bass=chords[min(bar+1,19)][0]
    # Electric bass with short chromatic approaches on alternate turnarounds.
    fifth=bass+7 if bass<42 else bass-5
    bassline=[(0,bass,.79),(1.14,fifth,.37),(1.66,bass+12,.20),(2.0,bass,.62),(2.72,bass,.29),(3.31,fifth,.27),(3.66,next_bass-1,.25)]
    if bar==19:
        bassline=[(0,bass,1.45),(2.0,bass+12,.48),(2.64,bass,1.16)]
    for t,p,d in bassline:
        note(b+t,2,p,88 if t==0 else 75,d)
    # Rhodes stabs, with upstroke guitar answers.
    for t,vel,length in ((.04,52,.47),(.59,45,.21),(1.58,58,.37),(2.11,60,.45),(3.58,52,.27)):
        if bar==19 and t>2.2:
            continue
        for k,p in enumerate(chord):
            note(b+t+k*.012,0,p,vel+k*2,length)
        if t in (.59,1.58,3.58):
            for k,p in enumerate(chord[1:4]):
                note(b+t+.021+k*.018,1,p-12 if k==0 else p,vel+10,.18)
    # Kick, snare backbeat, swung hat and occasional ride bell.
    for t,p,v in ((0,36,95),(.57,42,55),(1,38,78),(1.54,42,47),
                  (2,36,88),(2.57,42,62),(3,38,83),(3.55,46,52)):
        note(b+t,9,p,v+int(rng.integers(-6,7)),.09)
    for t in (0,1,2,3):
        note(b+t+.013,9,42,56 if t%2==0 else 61,.075)
    if bar in (2,5,8,10,12,15,18):
        for t,p in ((3.25,45),(3.52,47),(3.73,50)):
            note(b+t,9,p,67,.11)
    if bar in (0,9,15,19):
        note(b,9,49,65,.7)

fills={
    0: [(0,69,.40),(.63,72,.19),(1.14,76,.28),(1.63,74,.21),(2.20,77,.34),(3.55,76,.22)],
    2: [(2.58,71,.21),(3.02,74,.32),(3.58,76,.28)],
    4: [(2.58,76,.15),(3.01,79,.26),(3.57,76,.28)],
    6: [(1.56,67,.24),(2.10,71,.21),(2.62,74,.23),(3.57,78,.31)],
    8: [(2.53,72,.28),(3.0,69,.25),(3.54,67,.29)],
    9: [(0,69,.30),(.58,72,.38),(1.61,76,.43),(2.60,81,.54)],
    11: [(2.59,74,.18),(3.02,71,.25),(3.56,68,.33)],
    14: [(2.58,69,.19),(3.05,71,.31),(3.59,74,.35)],
    15: [(0,76,.60),(1.0,80,.47),(1.58,83,.40),(2.06,86,.55),(3.10,83,.34)],
    16: [(0,84,.51),(.63,81,.34),(1.58,76,.47),(2.58,81,.26),(3.02,84,.54)],
    17: [(1.06,81,.31),(1.61,76,.44),(2.63,72,.40)],
    18: [(2.56,71,.24),(3.05,68,.29)],
    19: [(2.65,69,1.09)]
}
for bar, lines in fills.items():
    for t,p,d in lines:
        note(bar*4+t,1,p,79-int(t*3),d)
        if bar in (15,16,17,19):
            note(bar*4+t+.035,3,p+12,64-int(t*3),d*.74)
for p in (57,60,64,67,71):
    note(78.64,0,p,68,1.2)
for p in (60,64,69):
    note(78.65,4,p,61,.33)
note(78.68,9,49,71,.73)

frames=SR*38
data=np.zeros((frames,2),np.float32)
last=0
for now,on,channel,pitch,vel in sorted(events)+[(frames,0,9,0,0)]:
    if now>frames:
        break
    if now>last:
        buf=data[last:now]
        render(synth,len(buf),buf.ctypes.data,0,2,buf.ctypes.data,1,2)
    if on:
        play(synth,channel,pitch,vel)
    else:
        stop(synth,channel,pitch)
    last=now
fade=round(.41*SR)
data[-fade:]*=np.linspace(1,0,fade)[:,None]**1.5
data=np.clip(data*(.94/max(.94,np.max(abs(data)))),-1,1)
with wave.open(str(Path(__file__).with_name("score.wav")),"wb") as f:
    f.setparams((2,2,SR,0,"NONE",""))
    f.writeframes((data*32767).astype("<i2").tobytes())
