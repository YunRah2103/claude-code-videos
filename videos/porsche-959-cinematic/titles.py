"""Restrained YUB Open Sans documentary overlays."""

from pathlib import Path
import sys

from PIL import Image,ImageDraw,ImageFont


def font(weight,size):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/open-sans/OpenSans-{weight}.ttf",size)


def plate(name,frames):
    """Use a top shadow that retains the warehouse fixtures and avoids strokes."""
    image=Image.new("RGBA",(1080,1920))
    shift=ImageDraw.Draw(image)
    for y in range(556):
        alpha=round(132*max(0,1-y/557)**.75)
        shift.line((0,y,1080,y),fill=(5,10,15,alpha))
    d=ImageDraw.Draw(image)
    white=(244,240,226,255)
    amber=(203,166,102,255)
    if name=="hook":
        d.rectangle((76,193,156,200),fill=amber)
        d.text((72,236),"AMERICA BLOCKED",font=font("CondBold",102),fill=white)
        d.text((72,333),"BILL GATES' PORSCHE.",font=font("CondBold",102),fill=white)
    else:
        d.rectangle((76,174,151,181),fill=amber)
        d.text((72,205),"1999",font=font("CondBold",168),fill=white)
        d.text((81,377),"SHOW OR DISPLAY   /   13 AUGUST",font=font("Bold",33),fill=amber)
    image.save(frames/f"{name}.png")


if __name__=="__main__":
    dest=Path(sys.argv[1])
    dest.mkdir(parents=True,exist_ok=True)
    for title in ("hook","year"):
        plate(title,dest)
