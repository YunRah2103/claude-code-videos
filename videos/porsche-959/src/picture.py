"""Render and caption the Porsche 959 production using the shared YUB stage."""
from argparse import ArgumentParser
from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw

VIDEOS = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(VIDEOS/slug/"src") for slug in ("ford-gt","phantom-syntopia","jaguar-xj220")]
from lighting import Stage
import props
from render import BOLD, CREAM, HERO, grade, typefit

import shots959 as shots
import vehicle959

FPS = 30
CUTS = tuple(t for t,_ in shots.CUTS)
CAPTIONS = Path(__file__).resolve().parents[1]/"captions.json"
MINT = (160,247,217)
ORANGE = (255,199,117)
RED = (255,104,94)
KEYS = ("BILL GATES","PORSCHE","959","US SAFETY","FOR YEARS","COLLECTORS",
        "EXEMPTION","1999","TOOK EFFECT","SO RICH","DREAM CAR","FEDERAL LAW")


@lru_cache(maxsize=80)
def graphics(w,h,title,sub,caption,focus,stamp):
    r=w/1080
    layer=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(layer)
    if title:
        for i,line in enumerate(title.split("|")):
            typefit(d,line,65*r,(171+i*96)*r,100*r,862*r,r,
                    CREAM if i==0 else MINT,HERO)
    if sub:
        typefit(d,sub,69*r,320*r,32*r,854*r,r,ORANGE,BOLD)
    if stamp:
        card=Image.new("RGBA",(round(360*r),round(108*r)))
        pen=ImageDraw.Draw(card)
        pen.rounded_rectangle((3*r,3*r,357*r,105*r),radius=10*r,
                              fill=(62,18,29,225),outline=RED,width=max(1,round(5*r)))
        typefit(pen,"REJECTED",180*r,51*r,58*r,331*r,r,RED,HERO,"mm")
        card=card.rotate(10,resample=Image.Resampling.BICUBIC,expand=True)
        layer.paste(card,(round(607*r),round(768*r)),card)
    if caption:
        cx=492*r
        line1,line2=caption.split("|")
        if line1:
            typefit(d,line1,cx,1435*r,58*r,854*r,r,CREAM,BOLD,"mm")
        typefit(d,line2,cx,(1504 if line1 else 1469)*r,
                (63 if focus else 59)*r,854*r,r,MINT if focus else CREAM,BOLD,"mm")
    return layer


def caption_text(line,focus):
    text=line.upper().rstrip(".,")
    before, match, after=text.partition(focus)
    if match and not after:
        return before.strip()+"|"+match,True
    words=text.split()
    if len(text)>21 and len(words)>3:
        middle=len(words)//2
        return " ".join(words[:middle])+"|"+" ".join(words[middle:]),False
    return "|"+text,False


def frame(stage,t,captions):
    index=bisect_right(CUTS,t)-1
    start,name=shots.CUTS[index]
    eye,aim,palette,fov,roll=getattr(shots,name)(stage,t-start,t)
    w,h=stage.width,stage.height
    picture=Image.frombytes("RGB",(w,h),stage.draw(eye,aim,t,palette,fov,roll),"raw","RGB",0,-1)
    tone=grade(w,h,t<3 or 13.23<=t<15.30)
    picture.paste(tone,(0,0),tone)
    title=sub=caption=""
    focus=False
    if t<3 and name!="reject":
        title="EVEN BILL GATES|COULDN’T BUY|HIS WAY OUT."
    elif 13.23<=t<15.30:
        title="1999"
        sub="SHOW OR DISPLAY TAKES EFFECT"
    elif 6.33<=t<7.68:
        title="HE WAITED|FOR YEARS."
    for i,line in enumerate(captions):
        if line["start"]<=t<line["end"]:
            caption,focus=caption_text(line["text"],KEYS[i])
            break
    layer=graphics(w,h,title,sub,caption,focus,.27<=t<2.48)
    picture.paste(layer,(0,0),layer)
    return picture


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("stills","video"))
    p.add_argument("output",type=Path)
    p.add_argument("--width",type=int,default=1080)
    p.add_argument("--captions",type=Path,default=CAPTIONS)
    p.add_argument("--end",type=float,default=shots.DURATION)
    p.add_argument("--times",nargs="+",type=float)
    a=p.parse_args()
    w=a.width
    h=round(w*8/9)*2
    stage=Stage(w,h)
    props.register(stage)
    shots.register(stage)
    vehicle959.register(stage)
    captions=json.loads(a.captions.read_text())["lines"]
    if a.mode=="stills":
        a.output.mkdir(exist_ok=True,parents=True)
        for t in a.times or [item[0]+.39 for item in shots.CUTS]:
            frame(stage,t,captions).save(a.output/f"{t:05.2f}.jpg",quality=94)
        return
    a.output.parent.mkdir(exist_ok=True,parents=True)
    command=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}",
             "-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","17",
             "-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709",
             "-color_trc","bt709","-threads","4","-movflags","+faststart",str(a.output)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as process:
        for i in range(round(a.end*FPS)):
            process.stdin.write(frame(stage,i/FPS,captions).tobytes())
            if i%(FPS*3)==0:
                print(f"Rendered through {i/FPS:.1f}s",flush=True)
        process.stdin.close()
        if process.wait():
            raise SystemExit("Picture encode failed")


if __name__=="__main__":
    main()
