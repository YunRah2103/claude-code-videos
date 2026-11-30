"""Burn-in title and caption cues. Preview uses the same ASS styling as final."""
from pathlib import Path
import sys
HEADER="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hook,Open Sans,88,&H00F9F5EF,&H000000FF,&H00201914,&H80201914,-1,0,0,0,100,100,1,0,1,3,2,8,80,120,240,1
Style: Caption,Open Sans,49,&H00F9F5EF,&H000000FF,&H00201914,&H80201914,-1,0,0,0,100,100,0,0,1,3,2,2,90,140,360,1
Style: Label,Open Sans,38,&H00E1D0B8,&H000000FF,&H00201914,&H80201914,-1,0,0,0,100,100,2,0,1,2,1,8,90,120,185,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
CUES=[
 (0,2.9,"Hook",r"£1,000,000.\NNO CARPETS."),
 (2.9,3.85,"Caption","Sold for a million pounds."),
 (3.95,5.7,"Caption","Three years earlier,"),
 (5.7,7.35,"Hook",r"400 F40s\NPLANNED"),
 (7.45,8.5,"Caption","Demand went crazy."),
 (8.65,11.9,"Caption",r"Collectors started\Npaying fortunes."),
 (7,17,"Label","CINEMATIC RECONSTRUCTION"),
 (12,14.4,"Caption",r"Formula One driver\NNigel Mansell"),
 (14.4,15.15,"Hook","£1,000,000"),
 (15.35,18.55,"Caption",r"Ferrari built a race car\Nfor the road."),
 (18.75,21,"Caption","The rich turned it into"),
 (21,23.35,"Caption",r"a stock market\Non wheels."),
]
def stamp(t):
    s,h=divmod(round(t*100),100);m,s=divmod(s,60)
    return f"0:{m:02d}:{s:02d}.{h:02d}"
def write(path, offset=None):
    cues=CUES if offset is None else [(0,1,c,d) for a,b,c,d in CUES if a<=offset<b]
    Path(path).write_text(HEADER+"".join(f"Dialogue: 0,{stamp(a)},{stamp(b)},{c},,0,0,0,,{d}\n" for a,b,c,d in cues),encoding="utf-8")
if __name__=="__main__":
    write(sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else None)
