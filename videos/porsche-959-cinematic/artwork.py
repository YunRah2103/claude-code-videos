"""Generate the approved import record and new storage and policy inserts."""

import importlib
from pathlib import Path
import sys
from random import Random

from PIL import Image,ImageDraw,ImageFont
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))

base=importlib.import_module("videos.porsche-959-visual-test.paper")
FONTS=Path("/usr/share/fonts/truetype/open-sans")


def font(n,bold=False):
    return ImageFont.truetype(str(FONTS/("OpenSans-Bold.ttf" if bold else "OpenSans-Regular.ttf")),n)


def ruled_stock(width,height,tone):
    noise=np.random.default_rng(959).normal(0,1.65,(height,width,1))
    return Image.fromarray(np.uint8(np.clip(noise+np.array(tone),0,255)),"RGB")


def produce(dest):
    base.graphics(dest)
    ink=(32,40,48)
    for year in (1993,1995,1997,1998):
        pic=ruled_stock(800,930,(214,204,180))
        d=ImageDraw.Draw(pic)
        d.rectangle((43,44,756,124),fill=(46,53,58))
        d.text((75,63),"BONDED STORAGE  /  INVENTORY",font=font(35,True),fill=(220,215,198))
        d.text((396,341),str(year),font=font(207,True),anchor="mm",fill=ink)
        d.line((57,508,743,508),fill=(74,75,71),width=4)
        for i in range(4):
            for j in range(7):
                label=str(j+1+i*7)
                d.text((102+j*98,575+i*75),label,font=font(29),anchor="mm",fill=ink)
        pic.save(dest/f"storage_{year}.png")
    pic=ruled_stock(960,1300,(209,198,178))
    d=ImageDraw.Draw(pic)
    d.rectangle((54,64,906,132),fill=(41,49,54))
    d.text((80,80),"VEHICLE IMPORT POLICY  /  WORKING DRAFT",font=font(29,True),fill=(217,211,192))
    d.text((64,184),"SHOW OR DISPLAY",font=font(64,True),fill=ink)
    d.text((68,270),"Conditional entry for eligible vehicles",font=font(33),fill=ink)
    for j,(heading,body) in enumerate((
        ("01   Eligibility","Historical or technological significance"),
        ("02   Review","Application and agency approval"),
        ("03   Conditions","Limited operation and applicable requirements"),
    )):
        y=378+j*162
        d.line((69,y-13,891,y-13),fill=(103,101,93),width=3)
        d.text((72,y+10),heading,fill=ink,font=font(30,True))
        d.text((72,y+64),body,fill=ink,font=font(27))
    d.line((67,1069,894,1069),fill=ink,width=3)
    d.text((71,1093),"WORKING COPY   /   REVIEWED BY",font=font(22,True),fill=ink)
    d.text((71,1200),"Dramatised document",font=font(21),fill=(98,97,88))
    pic.save(dest/"rule_unsigned.png")
    rng=Random(905)
    points=[(int(291+i*4.3),int(1038+18*np.sin(i*.27)+7*np.sin(i*1.17)+rng.uniform(-1,1))) for i in range(68)]
    d.line(points,fill=(28,38,58),width=5,joint="curve")
    d.line((310,1051,608,1028),fill=(41,48,64),width=3)
    pic.save(dest/"rule_signed.png")


if __name__=="__main__":
    produce(Path(sys.argv[1]))
