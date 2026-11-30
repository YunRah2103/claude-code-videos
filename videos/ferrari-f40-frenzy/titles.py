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
Style: Hook,Open Sans,102,&H00F9F5EF,&H000000FF,&H00201914,&H80201914,-1,0,0,0,100,100,1,0,1,3,2,8,80,120,240,1
Style: Caption,Open Sans,49,&H00F9F5EF,&H000000FF,&H00201914,&H80201914,-1,0,0,0,100,100,0,0,1,3,2,2,90,140,360,1
Style: Label,Open Sans,38,&H00E1D0B8,&H000000FF,&H00201914,&H80201914,-1,0,0,0,100,100,2,0,1,2,1,8,90,120,185,1

Style: Watermark,Open Sans,32,&H45F9F5EF,&H000000FF,&H70201914,&H80201914,-1,0,0,0,100,100,1,0,1,1,0,7,68,68,122,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
CUES = [
    (0, 22.2, "Watermark", "yub_cars"),
    (0, 3.0, "Hook", r"£1,000,000.\N{\c&H9FAEFF&}NO CARPETS."),
    (2.34, 3.75, "Caption", "Sold for a million pounds."),
    (3.99, 5.49, "Caption", "Three years earlier,"),
    (5.49, 7.27, "Hook", r"400 F40s\NPLANNED"),
    (7.43, 8.44, "Caption", "Demand went crazy."),
    (8.62, 10.84, "Caption", r"Collectors started\Npaying fortunes."),
    (7, 17, "Label", "CINEMATIC RECONSTRUCTION"),
    (11.04, 12.48, "Caption", "Even a Formula One driver."),
    (12.48, 14.08, "Caption", "Nigel Mansell"),
    (14.08, 15.25, "Hook", "£1,000,000"),
    (15.35, 17.79, "Caption", r"Ferrari built a race car\Nfor the road."),
    (18.79, 20.00, "Caption", "The rich turned it into"),
    (20.00, 22.2, "Caption", r"a stock market\Non wheels."),
]
def stamp(t):
    s,h=divmod(round(t*100),100);m,s=divmod(s,60)
    return f"0:{m:02d}:{s:02d}.{h:02d}"
def write(path, offset=None):
    cues=CUES if offset is None else [(0,1,c,d) for a,b,c,d in CUES if a<=offset<b]
    Path(path).write_text(HEADER+"".join(f"Dialogue: 0,{stamp(a)},{stamp(b)},{c},,0,0,0,,{d}\n" for a,b,c,d in cues),encoding="utf-8")
if __name__=="__main__":
    write(sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else None)
