"""Paperwork, key, retail fixtures and legible practical lettering."""
from functools import lru_cache
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from lighting import CARBON, METAL, PAINT
from models import CLOTH, EMIT, MATT
from studio import quad, rotation

PAPER="ffefd5"
INK="21304a"
TEAL="0b8a82"
RUST="b6423b"
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
WORDS=("PURCHASE AGREEMENT","APPLICATION","JOHN CENA","KEEP IT","2 YEARS","SIGNED",
       "SOLD","CIVIL CLAIM","AGREEMENT","CHARITY","TERMS & CONDITIONS","FORD GT")


@lru_cache
def text_mesh(value):
    face=ImageFont.truetype(FONT,38)
    bound=face.getbbox(value)
    pic=Image.new("L",(bound[2]+4,bound[3]-bound[1]+4))
    ImageDraw.Draw(pic).text((2,2-bound[1]),value,font=face,fill=255)
    mask=np.asarray(pic)>100
    h,w=mask.shape
    verts=[]
    for iy,row in enumerate(mask):
        points=np.flatnonzero(np.diff(np.r_[False,row,False]))
        z0=.5-iy/h
        z1=z0-1/h
        for i,j in zip(points[::2],points[1::2]):
            a,b=i/w-.5,j/w-.5
            quad(((a,0,z0),(a,0,z1),(b,0,z1),(b,0,z0)),verts,[(0,-1,0)]*4)
    return verts,w/h


def register(studio):
    for word in WORDS:
        vertices,_=text_mesh(word)
        studio.mesh("letter_"+word,vertices)


class Prop:
    def __init__(self,s,o,x=0,y=0,z=0):
        self.s=s
        self.o=np.asarray(o)
        self.r=rotation(x,y,z)
    def p(self,p):
        return self.o+self.r@p
    def box(self,p,scale,col,finish=MATT,kind="box",rot=None):
        self.s.obj(kind,self.p(p),scale,col,finish,self.r if rot is None else self.r@rot)
    def bar(self,a,b,r,col,finish=MATT,kind="rod"):
        self.s.bar(self.p(a),self.p(b),r,col,finish,kind)
    def type(self,name,p,maximum,h,colour=INK):
        _,aspect=text_mesh(name)
        scale=min(maximum/aspect,h)
        self.box(p,(aspect*scale,1,scale),colour,(0.,.77,0.,.035),kind="letter_"+name)


def sheet(s,o,kind="form",width=.52,height=.68,rx=0,ry=0,rz=0,paper=PAPER,depth=.019):
    p=Prop(s,o,rx,ry,rz)
    p.box((0,0,0),(width,depth,height),paper,kind="box")
    y=-depth*.5-.003
    def title(z,text,high=.08,col=INK):
        p.type(text,(0,y,z*height),width*.83,height*high,col)
    if kind=="contract":
        title(.282,"PURCHASE AGREEMENT",.057)
        title(.078,"KEEP IT",.100)
        title(-.060,"2 YEARS",.182,RUST)
        p.box((0,y,-.305*height),(width*.68,.004,height*.008),"a29985",kind="cube")
        return p
    if kind in ("sold","charity","settled","folder"):
        key={"sold":"SOLD","charity":"CHARITY","settled":"AGREEMENT","folder":"TERMS & CONDITIONS"}[kind]
        title(.025,key,.20 if kind!="folder" else .13,TEAL if kind in ("settled","charity") else RUST)
        return p
    title(.31,{"form":"APPLICATION","cena":"JOHN CENA","legal":"CIVIL CLAIM","open":"PURCHASE AGREEMENT"}[kind],.072)
    p.box((0,y,.228*height),(width*.73,.003,height*.009),"c79350",kind="cube")
    if kind=="cena":
        p.box((-.235*width,y,.061*height),(width*.20,.005,height*.23),"618188")
    for i in range(7):
        start=.145-i*.070
        left=.18 if kind=="cena" and i<4 else 0
        n=width*((.56 if i%3 else .68)-left*.7)
        p.box((left*width*.52,y,start*height),(n,.002,height*.009),"acac9b",kind="cube")
    if kind in ("open","legal"):
        p.box((-.22*width,y,-.36*height),(.26*width,.003,.043*height),RUST,kind="soft")
    return p


def fob(s,o,scale=1.,rx=0,ry=0,rz=0):
    p=Prop(s,o,rx,ry,rz)
    def shape(pos,size,col,finish=MATT,model="soft"):
        p.box(np.asarray(pos)*scale,np.asarray(size)*scale,col,finish,kind=model)
    shape((0,0,0),(.28,.103,.535),"202939",CARBON)
    shape((0,-.037,-.018),(.252,.065,.495),"7a8aa6",METAL)
    shape((0,-.074,-.018),(.222,.035,.467),"202a3a",CARBON)
    for z in (-.09,.027,.124):
        shape((0,-.094,z),(.159,.015,.068),"445674",METAL)
        shape((0,-.104,z),(.048,.005,.010),"d0d8de",EMIT,"box")
    p.bar((-.057,0,.236),(0,0,.309),.013*scale,"9c9e9d",METAL)
    p.bar((0,0,.309),(.056,0,.236),.013*scale,"9c9e9d",METAL)


def ink_stamp(s,o,rx=0,rz=0):
    p=Prop(s,o,rx,0,rz)
    p.box((0,0,.041),(.35,.22,.082),"a84239")
    p.box((0,0,.105),(.31,.19,.054),"604737")
    p.box((0,0,.185),(.064,.064,.145),"bb7850",kind="cyl")
    p.box((0,0,.275),(.15,.103,.07),"b77f55",kind="orb")


def gavel(s,o,rx=0,rz=0,scale=1.):
    p=Prop(s,o,rx,0,rz)
    p.bar((-.14*scale,0,0),(.14*scale,0,0),.092*scale,"794937",METAL,"cyl")
    p.bar((-.060*scale,0,0),(.060*scale,0,0),.095*scale,"d4a55d",METAL,"cyl")
    p.bar((0,0,0),(0,.545*scale,0),.037*scale,"9a643f",MATT,"cyl")


def case(s,o,scale=1.,yaw=0,opened=0.):
    x,y,z=o
    p=Prop(s,o,0,0,yaw)
    p.box((0,0,.10*scale),(1.03*scale,.59*scale,.185*scale),"252e44",CARBON)
    for a in (-1,1):
        p.box((a*.36*scale,-.306*scale,.091*scale),(.132*scale,.045*scale,.088*scale),"d1a664",METAL)
    p.bar((-.140*scale,-.335*scale,.103*scale),(.140*scale,-.335*scale,.103*scale),.030*scale,"c49a67",METAL)
    hinge=p.p((0,.275*scale,.188*scale))
    lid=Prop(s,hinge,-opened,0,yaw)
    lid.box((0,-.270*scale,.035*scale),(1.035*scale,.581*scale,.077*scale),"354258",CARBON)


def plant(s,x,y,z=.0,size=1.,pot="bf7359"):
    s.obj("cone",(x,y,z+.21*size),(.235*size,.235*size,.40*size),
          pot,(0.,.49,0.,0.),rotation(x=math.pi))
    s.obj("cyl",(x,y,z+.396*size),(.221*size,.221*size,.027*size),"533d39")
    for i in range(8):
        a=i*2.399
        vv=(x+math.cos(a)*.28*size,y+math.sin(a)*.28*size,z+(.64+(i%5)*.081)*size)
        s.bar((x,y,z+.36*size),vv,.012*size,"446e55")
        s.obj("facet",vv,(.085*size,.180*size,.046*size),("5aa46c","2d795e","73ae82")[i%3],
              rot=rotation(x=.46+i*.04,z=a+1.57))
