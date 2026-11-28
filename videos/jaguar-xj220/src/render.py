"""Render stills or H.264 picture with the Ford GT OpenGL pipeline."""
from argparse import ArgumentParser
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

VIDEOS=Path(__file__).resolve().parents[2]
sys.path[1:1]=[str(VIDEOS/"ford-gt"/"src"),str(VIDEOS/"phantom-syntopia"/"src")]
from lighting import Stage
import jaguar
import props
import shots

DUR=36.0
FPS=30
TIMES=tuple(t for t,_ in shots.SHOTS)
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
HERO="/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-BoldOblique.ttf"
CREAM=(255,248,230)
MINT=(163,248,202)
GOLD=(255,201,116)
INK=(10,32,41)
TITLES={
    "show":("1988 MOTOR SHOW","BIRMINGHAM, ENGLAND"),
    "reveal":("THE XJ220 CONCEPT","V12  /  FOUR-WHEEL DRIVE"),
    "mechanical":("12 CYLINDERS → 6","3.5-LITRE TWIN-TURBO V6"),
    "deposit":("£50,000 DEPOSIT","SOME BUYERS WANTED OUT"),
    "court":("JAGUAR WON","ILLUSTRATIVE REENACTMENT"),
    "record":("213 MPH","WORLD’S FASTEST PRODUCTION CAR AT THE TIME"),
}


@lru_cache
def font(path,px):
    return ImageFont.truetype(path,max(9,round(px)))


def typefit(d,text,x,y,size,width,scale,colour=CREAM,face=BOLD,anchor="lt"):
    f=font(face,size)
    actual=d.textlength(text,font=f)
    if actual>width:
        f=font(face,size*width/actual)
    d.text((x,y+3*scale),text,font=f,fill=(8,22,30,178),anchor=anchor,
           stroke_width=max(1,round(4*scale)),stroke_fill=(9,24,33,105))
    d.text((x,y),text,font=f,fill=colour,anchor=anchor,
           stroke_width=max(1,round(scale)),stroke_fill=(12,34,43,195))


@lru_cache
def grade(w,h,at_top):
    y=np.linspace(0,1,h,dtype="f4")[:,None]
    x=np.linspace(-1,1,w,dtype="f4")[None,:]
    v=.14*x*x+.08*(y*2-1)**2
    if at_top:
        v+=.43*np.exp(-((y-.135)/.155)**2)
    else:
        v+=.23*np.exp(-((y-.8)/.137)**2)
    rgba=np.zeros((h,w,4),np.uint8)
    rgba[:,:,:3]=INK
    rgba[:,:,3]=(v*255).astype(np.uint8)
    return Image.fromarray(rgba,"RGBA")


@lru_cache
def overlay(w,h,name):
    r=w/1080
    layer=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(layer)
    x=75*r
    if name=="opening":
        typefit(d,"V12 REVEALED.",x,166*r,107*r,864*r,r,CREAM,HERO)
        typefit(d,"V6 DELIVERED.",x,279*r,112*r,864*r,r,MINT,HERO)
        return layer
    if name in TITLES:
        title,sub=TITLES[name]
        y=h*(.134 if name in ("show","record") else .776)
        d.rounded_rectangle((x,y,x+105*r,y+8*r),radius=4*r,fill=MINT)
        typefit(d,title,x,y+23*r,(139 if name=="record" else 75)*r,865*r,r,MINT if name=="record" else CREAM,HERO)
        typefit(d,sub,x,y+(143 if name=="record" else 101)*r,33*r,850*r,r,GOLD)
    return layer


def frame(stage,t):
    index=bisect_right(TIMES,t)-1
    start,name=shots.SHOTS[index]
    u=t-start
    eye,aim,palette,fov,roll=getattr(shots,name)(stage,u,t)
    pixels=stage.draw(eye,aim,t,palette,fov,roll)
    w,h=stage.width,stage.height
    picture=Image.frombytes("RGB",(w,h),pixels,"raw","RGB",0,-1)
    tone=grade(w,h,name in ("opening","show","record"))
    picture.paste(tone,(0,0),tone)
    if name in ("opening",*TITLES):
        p=overlay(w,h,name)
        picture.paste(p,(0,0),p)
    if name in ("drivetrain","ending"):
        scale=w/1080
        d=ImageDraw.Draw(picture,"RGBA")
        if name=="drivetrain":
            label="FOUR-WHEEL DRIVE" if u<1.34 else "REAR-WHEEL DRIVE"
            typefit(d,label,74*scale,h*.765,71*scale,865*scale,scale,CREAM,HERO)
            typefit(d,"1988 CONCEPT" if u<1.34 else "PRODUCTION XJ220",76*scale,h*.814,33*scale,800*scale,scale,GOLD)
        else:
            for text,y,col in (("HALF THE CYLINDERS.",.75,CREAM),("STILL THE FASTEST.",.807,MINT)):
                if y<.8 or u>.88:
                    typefit(d,text,74*scale,h*y,78*scale,865*scale,scale,col,HERO)
    return picture


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("stills","video"))
    parser.add_argument("output",type=Path)
    parser.add_argument("--width",type=int,default=1080)
    parser.add_argument("--times",nargs="*",type=float)
    parser.add_argument("--start",type=float,default=0.)
    parser.add_argument("--end",type=float,default=DUR)
    args=parser.parse_args()
    w=args.width
    h=round(w*16/9/2)*2
    stage=Stage(w,h)
    props.register(stage)
    jaguar.register(stage)
    if args.mode=="stills":
        args.output.mkdir(exist_ok=True,parents=True)
        for t in args.times or (0.,.18,.5,1.,1.5,2.1,2.97,3.2,5.4,7.3,10.7,14.,17.35,20.56,23.68,27.,30.,33.6):
            frame(stage,t).save(args.output/f"{t:05.2f}.jpg",quality=94)
        return
    args.output.parent.mkdir(exist_ok=True,parents=True)
    ffmpeg=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}",
            "-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","17",
            "-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709",
            "-color_trc","bt709","-threads","3","-movflags","+faststart",str(args.output)]
    with subprocess.Popen(ffmpeg,stdin=subprocess.PIPE) as process:
        for i in range(round(args.start*FPS),round(args.end*FPS)):
            process.stdin.write(frame(stage,i/FPS).tobytes())
            if i%(FPS*3)==0:
                print(f"Rendered through {i/FPS:.1f}s",flush=True)
        process.stdin.close()
        if process.wait():
            raise SystemExit("Picture encode failed")


if __name__=="__main__":
    main()
