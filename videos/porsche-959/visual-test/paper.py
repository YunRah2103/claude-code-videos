"""Generate desk paperwork art and an imperfect, pressed-ink rejection mark."""

from pathlib import Path
from random import Random
import sys

from PIL import Image, ImageDraw, ImageFont
import numpy as np

FONT_DIR=Path("/usr/share/fonts/truetype/open-sans")
W,H=960,1280


def font(size,bold=False):
    return ImageFont.truetype(str(FONT_DIR/("OpenSans-Bold.ttf" if bold else "OpenSans-Regular.ttf")),size)


def graphics(dest):
    r=Random(959)
    noise=np.random.default_rng(959).normal(0,1.8,(H,W,1))
    paper=Image.fromarray(np.uint8(np.clip(noise+np.array([208,195,171]),0,255)),"RGB")
    d=ImageDraw.Draw(paper)
    ink=(44,50,54)
    label=(77,77,75)
    d.rectangle((55,59,905,121),fill=(39,49,57))
    d.text((78,78),"UNITED STATES  /  PORT OPERATIONS",fill=(214,211,197),font=font(22,True))
    d.text((58,165),"VEHICLE IMPORT",fill=ink,font=font(60,True))
    d.text((58,234),"INSPECTION RECORD",fill=ink,font=font(54,True))
    d.line((59,325,902,325),fill=ink,width=4)
    for y,k,v in ((361,"MANUFACTURER","PORSCHE"),(457,"VEHICLE TYPE","959"),
                    (554,"ENTRY CLASS","PASSENGER VEHICLE"),(650,"STATUS","SAFETY REVIEW")):
        d.text((63,y),k,fill=label,font=font(20,True))
        d.text((391,y-5),v,fill=ink,font=font(32,True))
        d.line((61,y+46,900,y+46),fill=(132,128,117),width=2)
    d.rectangle((61,742,900,1004),outline=(152,145,130),width=2)
    d.text((77,761),"INSPECTOR USE ONLY",fill=label,font=font(19,True))
    d.line((61,1083,900,1083),fill=ink,width=3)
    d.text((63,1106),"BAY 04  /  ENTRY CONTROL",fill=ink,font=font(22,True))
    d.text((63,1164),"Inspection copy",fill=label,font=font(21))
    x=679
    for i in range(38):
        bar=r.randint(1,6)
        d.rectangle((x,1167,x+bar,1219),fill=ink)
        x+=bar+r.randint(1,4)
    paper.save(dest/"record.png")

    stamp=Image.new("RGBA",(670,151))
    mark=ImageDraw.Draw(stamp)
    color=(91,17,13,253)
    mark.rounded_rectangle((4,4,666,147),radius=12,outline=color,width=9)
    mark.text((335,68),"REJECTED",font=font(100,True),anchor="mm",fill=color,stroke_width=1)
    data=np.asarray(stamp).copy()
    rng=np.random.default_rng(219)
    ink_loss=rng.random(data.shape[:2])
    data[:,:,3]=np.uint8(data[:,:,3]*np.where(ink_loss<.046,.09,np.where(ink_loss<.21,.73,.97)))
    stamp=Image.fromarray(data).rotate(10,Image.Resampling.BICUBIC,expand=True)
    paper.paste(stamp,(156,760),stamp)
    paper.save(dest/"record_rejected.png")


if __name__=="__main__":
    graphics(Path(sys.argv[1]))
