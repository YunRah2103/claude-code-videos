"""Camera blocking and the 12 shots of the Ford GT story."""
import math

import numpy as np

from lighting import CARBON, FLOOR, METAL, PAINT, SOFT_LIGHT
from models import CHROME, CLOTH, EMIT, GRAIN, MATT, person
from props import PAPER, Prop, case, fob, gavel, ink_stamp, plant, sheet
from studio import ease, lerp, rotation
from vehicle import Group, gt

SHOW=("688b96","e4edf0","fff2d9","99ddff",.012)
DESK=("856854","ede6df","fff0cc","b6dce4",.017)
COURT=("6e5949","f0deca","ffe5ba","bedcec",.019)
STREET=("7daec0","edede9","fff1d6","a9eeff",.022)
TEAL="376e72"
WOOD="9c674b"
NAVY="233e55"
BRASS="d9b783"
GLASS_DUSK=(.35,.25,7.,0.)


def furniture(s,x,y,width=2.6,depth=1.10,z=.91,color=WOOD):
    s.obj("box",(x,y,z-.06),(width,depth,.127),color,GRAIN)
    s.obj("box",(x,y-depth*.51,z-.111),(width*.98,.026,.034),"d6ac71",METAL)
    for side in (-1,1):
        s.obj("box",(x+side*width*.40,y,(z-.1)/2),(.099,depth*.83,z-.11),"334954",CARBON)
    s.obj("box",(x,y+depth*.15,.385),(width*.81,.081,.097),color,GRAIN)


def sun_wall(s, y=5.0, courtroom=False):
    wall="465765" if courtroom else "619298"
    wood="8a6553" if courtroom else "ab664a"
    beams="d4ae6f" if courtroom else "d6ac79"
    s.obj("cube",(0,y,2.85),(22,.28,6.0),wall,CLOTH)
    s.obj("cube",(0,y-.125,.48),(20,.06,.97),wood,GRAIN)
    for i in range(-6,7):
        x=i*.83
        s.obj("box",(x,y-.187,2.54),(.102,.22,5.35),beams,METAL if courtroom else GRAIN)
        if i%2==0:
            s.obj("box",(x+.415,y-.177,3.74),(.664,.070,2.319),"b4d3d3",GLASS_DUSK)
            s.obj("box",(x+.415,y-.221,3.74),(.628,.022,2.279),"96c8d4",(.18,.34,0.,.55))
            s.obj("box",(x+.415,y-.239,3.17),(.62,.011,.054),"dce7dc",METAL)
    for z in (.12,1.015,2.55,4.93):
        s.obj("box",(0,y-.216,z),(14,.099,.055 if z>1.02 else .083),beams,METAL)


def motor_hall(s, floor="a3b1ae",plinth=True, y=5.15, rear_wall=False):
    s.obj("cube",(0,0,-.101),(100,100,.2),floor,FLOOR)
    if plinth:
        s.obj("cyl",(0,0,-.055),(2.83,2.83,.109),"89a7a5",FLOOR)
        s.obj("cyl",(0,0,-.094),(2.91,2.91,.043),"cfba91",METAL)
        s.obj("cyl",(0,0,-.20),(2.95,2.95,.079),"566b70",MATT)
    if rear_wall:
        sun_wall(Group(s,(0,0,0),math.pi),5.45)
    else:
        sun_wall(s,y)
    for x in (-6,-3,0,3,6):
        s.obj("box",(x,2.87,4.75),(.19,6.84,.19),"ad8068",GRAIN)
        s.obj("box",(x,2.46,4.62),(.096,5.50,.060),"ffe5c9",SOFT_LIGHT)
    for x in (-4.8,4.8):
        s.obj("box",(x,2.7,1.48),(.096,4.87,2.97),"d2a185",GRAIN)
        s.obj("box",(x*.966,2.64,1.29),(.095,3.86,.064),"f4c38e",METAL)
        plant(s,x*.74,3.74,size=1.35,pot="ba745f")
    for x in (-3.15,-2.98,2.98,3.15):
        s.obj("cube",(x,-1.92,.001),(.031,7.3,.006),"ebe0bf")
    for i in range(7):
        y=-3.8+i*.90
        s.obj("cube",(3.21,y,.004),(.147,.046,.005),"e5d7b8")
    for x in (-2.86,2.86):
        for y in (1.96,3.13):
            s.obj("cyl",(x,y,.038),(.122,.122,.076),"626e71",METAL)
            s.obj("cyl",(x,y,.445),(.038,.038,.84),"8d9b9d",CHROME)
            s.obj("orb",(x,y,.89),(.051,.051,.046),BRASS,METAL)
        s.line([(x,1.96,.879),(x,2.23,.786),(x,2.72,.786),(x,3.13,.879)],.018,"c26751",CLOTH)


def showroom_counter(s):
    motor_hall(s,"b4ac98",False,4.13)
    s.obj("box",(0,3.75,1.73),(4.25,.45,1.10),"567073",CLOTH)
    for i in range(9):
        x=(i-4)*.447
        s.obj("box",(x,3.497,1.67),(.407,.086,.91),("9b6d51","b0a18a","537d85")[i%3],GRAIN)
        s.obj("box",(x,3.443,1.88),(.163,.028,.036),"d3b384",METAL)
    s.obj("box",(0,3.50,2.31),(4.46,.54,.064),BRASS,GRAIN)
    furniture(s,0.,0.,3.08,1.12)
    plant(s,-1.98,2.2,size=.87,pot="917451")
    plant(s,1.88,1.85,size=.70,pot="8d654f")


def mug(s,o,color="348a84",tilt=0.):
    x,y,z=o
    p=Prop(s,o,tilt)
    p.box((0,0,.057),(.060,.060,.109),color,METAL,kind="cyl")
    p.box((0,0,.113),(.053,.053,.006),"694b3e",kind="cyl")
    pts=[(.055+.030*math.sin(i*math.pi/9),0,.059+.031*math.cos(i*math.pi/9)) for i in range(10)]
    for a,b in zip(pts,pts[1:]):
        p.bar(a,b,.008,color,METAL)


def courtroom(s,desk=True):
    s.obj("cube",(0,0,-.101),(60,60,.20),"a89680",FLOOR)
    sun_wall(s,4.16,courtroom=True)
    s.obj("box",(0,2.32,.149),(4.95,2.23,.300),"7c5544",GRAIN)
    s.obj("box",(0,1.26,.086),(5.07,.78,.168),"ad7c5d",GRAIN)
    s.obj("box",(0,2.51,.83),(3.54,1.13,.999),"825941",GRAIN)
    s.obj("box",(0,1.936,1.341),(3.67,.197,.098),"d0a47a",GRAIN)
    for x in (-1.23,-.41,.41,1.23):
        s.obj("box",(x,1.926,.83),(.722,.061,.720),"95674a",GRAIN)
        s.obj("box",(x,1.893,.84),(.582,.019,.495),"724c3f",GRAIN)
    for x in (-2.2,2.2):
        s.obj("box",(x,3.32,1.45),(.85,.57,2.32),"825941",GRAIN)
        for z in (.62,1.21,1.80,2.39):
            s.obj("box",(x,3.008,z),(.90,.64,.067),"b88a66",GRAIN)
            for i in range(5):
                h=.25+i*.016
                s.obj("box",(x-.28+i*.124,2.854,z+.035+h*.5),(.101,.242,h),
                      ("74655d","745247","9d7954","53615c","a0826c")[i],CLOTH)
    # A bronze balance forms the architectural centre of the illustrative hearing.
    y=3.908
    s.obj("cyl",(0,y,2.57),(.59,.59,.067),"2e4757",CARBON,rotation(x=math.pi/2))
    s.bar((0,y-.044,2.24),(0,y-.044,2.93),.026,BRASS,METAL)
    s.bar((-.40,y-.044,2.708),(.40,y-.044,2.708),.022,BRASS,METAL)
    for side in (-1,1):
        s.bar((side*.35,y-.047,2.70),(side*.44,y-.048,2.48),.010,BRASS,METAL)
        s.bar((side*.35,y-.047,2.70),(side*.24,y-.048,2.48),.010,BRASS,METAL)
        s.obj("cyl",(side*.34,y-.054,2.484),(.126,.041,.032),BRASS,METAL)
    for x in (-1.65,1.64):
        s.obj("orb",(x,3.844,2.33),(.119,.069,.176),"ffd097",SOFT_LIGHT)
        s.obj("box",(x,3.857,2.23),(.177,.157,.051),"b38758",METAL)
    if desk:
        furniture(s,0,-.16,2.99,1.13,.92,"946049")


def oddity(s):
    # A tiny suited goose on the courtroom bookshelf.
    x,y,z=-1.83,2.91,2.42
    s.obj("facet",(x,y,z+.090),(.114,.073,.095),"565666")
    s.obj("orb",(x-.035,y-.052,z+.205),(.044,.052,.106),"eddcc6")
    s.obj("facet",(x-.043,y-.047,z+.286),(.057,.052,.060),"eddcc6")
    s.obj("soft",(x-.039,y-.107,z+.277),(.060,.084,.026),"dca265")
    s.obj("orb",(x-.061,y-.089,z+.30),(.007,.005,.007),"1b2536")
    s.obj("soft",(x-.043,y-.109,z+.150),(.046,.016,.032),"a64d53")


def intro_actor(s,u,t):
    x,y=1.25,.534
    move=ease(.47,1.09,u)
    bob=.025*math.sin(t*4)
    person(s,(x,y,0),t,scale=1.07,yaw=-.16,pitch=.12-.27*move,lean=.09,
           expression="shock" if u<1.53 else "wry",glance=(-.012,-.002),
           reach_targets=((- .43,-.38,1.04),(.40,-.48,1.10)))
    sheet(s,(x-.045,y-.565,1.077+bob),kind="open",width=1.12,height=.96,rx=.025,
          ry=-.087+.11*move,rz=-.14)
    for i in range(3):
        sheet(s,(x-.045+.032*i,y-.536+i*.011,1.08-.016*i+bob),kind="open",
              width=1.11,height=.96,ry=-.081+.10*move+i*.035,rz=-.14,paper="decdb1")


def opening(s,u,t):
    motor_hall(s)
    s.contacts((0,0,.99,2.22),(1.24,.51,.38,.25))
    gt(s)
    intro_actor(s,u,t)
    return lerp((-3.15,-7.80,2.76),(-2.48,-7.23,2.56),ease(0,3.9,u)),(.06,-.15,.98),SHOW,48.,-.014


def nose(s,u,t):
    motor_hall(s)
    s.contacts((0,0,.94,2.21))
    gt(s)
    eye=lerp((1.57,-3.72,.94),(.31,-3.51,.60),ease(0,2.13,u))
    aim=lerp((.49,-1.844,.543),(.30,-1.90,.493),ease(0,2.13,u))
    return eye,aim,SHOW,43.,-.037


def cena(s,u,t):
    motor_hall(s,plinth=False)
    s.contacts((-.20,2.53,2.2,1.06),(.03,.21,.37,.25))
    gt(s,(-.13,2.53,0),yaw=-math.pi/2.45)
    q=ease(.23,1.27,u)
    x=-.029
    person(s,(x,.30,0),t,scale=1.11,yaw=.17,pitch=.15-.29*q,lean=-.14+.21*q,
           expression="smile" if u<.78 else "shock",wrestler=True,
           reach_targets=((- .36,-.44,.93+.13*q),(.34,-.40,.94+.13*q)))
    fob(s,(.03,-.28,.99+.190*q),1.76,rx=.08,ry=.32-.46*q,rz=.13)
    eye=lerp((.86,-3.19,1.82),(.59,-2.82,1.75),ease(0,2.58,u))
    return eye,(.03,.24,1.23),SHOW,46.,.012


def rear(s,u,t):
    motor_hall(s,rear_wall=True)
    s.contacts((0,0,.99,2.22))
    gt(s,wing=.050*ease(.25,1.1,u))
    eye=lerp((-3.00,6.28,2.16),(-2.61,5.83,1.92),ease(0,2.0,u))
    return eye,(.10,.72,.62),SHOW,56.,.012


def applications(s,u,t):
    showroom_counter(s)
    s.contacts((-.45,1.03,.30,.22),(.63,1.04,.29,.24),(0,.11,1.17,.46))
    q=ease(.43,1.25,u)
    person(s,(-.59,.90,0),t,scale=1.03,yaw=.28,pitch=.32-.40*q,lean=.12*q,
           expression="wry",glance=(.014,-.008),pose=("form","point",ease(1.03,1.65,u)))
    person(s,(.64,.99,0),t+1,scale=1.03,yaw=-.22,pitch=.23+.17*q,
           expression="shock",smith=True,pose=("form","recoil",q))
    case(s,(.002,-.012,.91),.78,-.10,1.17*ease(.17,.66,u))
    for i in range(18):
        lag=i*.042
        a=ease(.34+lag,1.03+lag,u)
        b=ease(1.0+lag,2.19+lag,u)
        launch=math.sin(a*math.pi*.91)
        x=.04+(i-8.5)*.081*b+math.sin(i*4.53)*.11*launch
        y=-.034-.32*b+.12*math.sin(i)*b
        z=1.11+i*.009+.78*launch-.17*b
        sheet(s,(x,y,z),width=.254,height=.319,rx=-1.52+launch*(.88+.34*math.sin(i)),
              ry=(i%4-2)*.18*launch,rz=.53*math.cos(i*5.15)*a)
    if u>.92:
        w=ease(.92,1.80,u)
        sheet(s,(-.58+.20*w,.134,1.43+.15*w),"cena",.382,.441,rx=-.41+.28*w,ry=-.15,rz=-.14)
    mug(s,(1.01,-.23,.92),tilt=.14*math.sin(15*u)*math.exp(-max(0,u-1.04)*6)*ease(.75,1.0,u))
    eye=lerp((1.38,-4.22,2.66),(.71,-3.87,2.47),ease(0,3.51,u))
    return eye,(0,.36,1.27),DESK,43.,.012


def contract(s,u,t):
    showroom_counter(s)
    s.contacts((0,.14,1.27,.48))
    lift=ease(.25,1.15,u)
    seal=ease(1.23,1.67,u)-ease(1.93,2.57,u)
    sheet(s,(0,-.027,.947),kind="contract",width=.98,height=.84,rx=-math.pi/2+.07,rz=-.12)
    for side in (-1,1):
        s.obj("box",(side*.435,.309,.966),(.077,.078,.038),"a4a083",METAL)
    py=.04+.24*(1-seal)
    ink_stamp(s,(.264-.27*seal,py,.957+.30*(1-seal)),rx=.17*(1-seal),rz=.23*(1-seal))
    person(s,(.258,.886,0),t,scale=.96,yaw=-.22,pitch=.14+.18*seal,
           expression="annoyed",smith=True,reach_targets=((- .26,-.31,.97),(.13,-.52,1.09-.09*seal)))
    # Rebound of the stationery follows the oversized stamp.
    fob(s,(-.414,-.255,1.006+.075*math.sin(11*u)*ease(1.60,1.73,u)*math.exp(-3*max(0,u-1.66))),
        .34,rx=-1.5,rz=.66)
    eye=lerp((.33,-2.08,2.93),(.17,-1.79,2.72),ease(0,3.92,u))
    recoil=.010*math.sin(29*u)*math.exp(-max(0,u-1.69)*12)*ease(1.61,1.72,u)
    return eye,(0,.03,.97),DESK,39.,-.017+recoil


def sale(s,u,t):
    motor_hall(s,plinth=False)
    travel=ease(.52,3.58,u)
    offset=(-.17,.65-3.9*travel,0)
    s.contacts((offset[0],offset[1],.98,2.21),(1.39,.85,.41,.27))
    gt(s,offset,yaw=.035,spin=3.90*travel)
    person(s,(1.24,.79,0),t,scale=1.03,yaw=-.26,pitch=.13,
           expression="smile",wrestler=True,pose=("form","shrug",ease(.7,1.42,u)))
    p=Prop(s,(1.34,.043,0),0,0,-.23)
    p.bar((0,0,.16),(0,0,1.39),.045,"825f4e",METAL,"cyl")
    p.box((0,0,.125),(.44,.30,.173),"54706d",CARBON)
    sheet(s,(1.306,-.006,1.34),"sold",.60,.39,rz=-.22)
    eye=lerp((3.15,-5.46,2.35),(3.59,-5.18,2.19),ease(0,3.33,u))
    return eye,(.25,-.11-.62*travel,.98),SHOW,48.,.015


def court(s,u,t):
    courtroom(s)
    oddity(s)
    s.contacts((0,-.10,1.40,.45),(-.71,.58,.33,.26),(.70,.53,.32,.25))
    q=ease(.27,1.37,u)
    person(s,(-.69,.595,0),t,scale=.99,yaw=.25,pitch=.11-.16*q,lean=.16*q,
           expression="shock",pose=("form","recoil",q),glance=(.018,0))
    person(s,(.65,.635,0),t,scale=1.05,yaw=-.14,pitch=.17,lean=-.09,
           expression="annoyed",smith=True,
           reach_targets=((- .42,-.52,1.12),(.43,-.36,1.10)))
    for i in range(13):
        z=.93+i*.017
        sheet(s,(.27+.044*math.sin(i),-.17+.017*math.sin(i*4),z),"legal",
              width=.66,height=.48,rx=-math.pi/2,rz=.11*math.sin(i*3),paper=("f1dabc","ecdfbc")[i%2])
    rise=(.85*math.sin(math.pi*ease(.20,1.76,u))) if u<1.76 else 0
    sheet(s,(.28-.49*q,-.24,1.48+rise-.33*q),"legal",.73,.58,rx=-.17-.40*q,
          ry=.19-.35*q,rz=.17)
    gavel(s,(1.09,-.415,1.043),rx=.10,rz=-.85,scale=.91)
    eye=lerp((.72,-3.47,2.20),(.49,-3.23,2.07),ease(0,3.33,u))
    return eye,(.01,.31,1.37),COURT,44.,-.014


def deal(s,u,t):
    courtroom(s)
    s.contacts((0,-.08,1.40,.45),(-.67,.53,.33,.24),(.69,.51,.32,.24))
    w=ease(.21,1.32,u)
    person(s,(-.64,.59,0),t,scale=1.07,yaw=.22,pitch=.08,lean=.10,
           expression="wry",reach_targets=((- .22,-.34,1.04),(.53,-.48,1.04)))
    person(s,(.61,.58,0),t+1,scale=1.05,yaw=-.30,pitch=.09,
           expression="smile",smith=True,reach_targets=((- .53,-.48,1.04),(.24,-.36,1.01)))
    lens=sheet(s,(.15-.26*w,-.25,.952+.052*w),"settled",.82,.51,rx=-1.40,rz=-.14+.29*w)
    lens.box((-.205,-.021,-.118),(.200,.019,.012),"8d8072")
    lens.box((.215,-.021,-.118),(.200,.019,.012),"8d8072")
    lens.bar((-.248,-.029,-.095),(-.146,-.029,-.060),.008,"283d6d")
    lens.bar((.153,-.029,-.071),(.248,-.029,-.093),.008,"283d6d")
    mug(s,(-.86,-.214,.936),"4b8180")
    mug(s,(1.06,-.207,.936),"c98556")
    eye=lerp((-.59,-3.30,2.60),(-.38,-3.02,2.46),ease(0,3.8,u))
    return eye,(0,.24,1.22),COURT,44.,.009


def charity(s,u,t):
    courtroom(s)
    s.contacts((0,-.03,1.43,.45))
    p=Prop(s,(.025,.013,1.161),0,0,.095)
    p.box((0,0,0),(.809,.553,.49),"528476",GRAIN)
    p.box((0,0,.244),(.882,.611,.064),"74a18d",GRAIN)
    p.box((0,-.027,.282),(.381,.078,.012),"1e3740",CARBON)
    p.type("CHARITY",(0,-.281,-.062),.648,.101,"eee7c9")
    for side in (-1,1):
        p.box((side*.406,-.007,-.025),(.035,.516,.491),"bca679",METAL)
    w=ease(.42,2.12,u)
    sheet(s,(.040,-.03,1.5+.311*(1-w)),"settled",.334,.27,rx=.23*(1-w),ry=.145*(1-w),
          paper="f2dfbd")
    thud=ease(1.32,1.76,u)
    for i in range(8):
        sheet(s,(.78,-.059,1.13+.050*i+.45*(1-thud)),"legal",
              .49,.32,rx=-1.55,rz=.14*math.sin(i),paper="dccfb0")
    gavel(s,(-.58,-.243,1.018),rx=.09,rz=-1.37)
    eye=lerp((.81,-2.52,2.10),(.33,-2.17,1.97),ease(0,2.84,u))
    return eye,(.106,-.02,1.23),COURT,44.,.015


def drive(s,u,t):
    s.obj("cube",(0,0,-.100),(100,100,.20),"919d93",FLOOR)
    s.obj("cube",(0,.8,-.004),(5.7,22,.021),"626f78",FLOOR)
    for x in (-2.32,2.32):
        s.obj("cube",(x,.8,.009),(.049,16,.011),"efe0b7")
        s.obj("box",(x*1.34,2.48,.27),(.22,15,.541),"b69475",GRAIN)
        for i in range(13):
            y=-3+i*.91
            s.obj("box",(x*1.35,y,.58),(.14,.29,.114),"d3b491",GRAIN)
    for j in range(15):
        ix=(j-7)*.87
        s.obj("box",(ix,8.25,.73+(j%4)*.315),(.70,.85,1.45+(j%4)*.615),
              ("9ba9a2","d6b59d","94a4a5","adbaaf")[j%4],MATT)
    for i in range(6):
        x=(-1)**i*(4.15+.36*(i//2))
        y=4.39+(i//2)*1.48
        s.obj("cyl",(x,y,.594),(.102,.102,1.16),"976b56",GRAIN)
        for z in (1.47,1.89,2.32):
            s.obj("facet",(x+.12*math.sin(i+z),y,z),(.60+(2.32-z)*.51,.53,.57),
                  ("609676","79aa7b","5c8f73")[i%3])
    w=ease(0,3.31,u)
    pos=(0,1.51-5.22*w,0)
    s.contacts((pos[0],pos[1],1.04,2.23))
    gt(s,pos,spin=5.22*w,wing=.11)
    eye=lerp((-2.04,-4.17,1.58),(-1.77,-6.31,1.21),w)
    aim=lerp((-.2,0,.64),(.088,-3.61,.62),w)
    return eye,aim,STREET,48.,-.012


def paperwork(s,u,t):
    motor_hall(s,rear_wall=True)
    s.contacts((0,0,.99,2.22),(1.20,1.01,.35,.22))
    w=ease(.16,1.51,u)
    gt(s,wing=.055+.19*w)
    person(s,(1.04,1.62,0),t,scale=1.03,yaw=2.76,pitch=.14-.23*w,lean=-.15,
           expression="wry",glance=(-.017,.008),pose=("form","shrug",ease(.82,1.60,u)))
    for i in range(17):
        rise=ease(.15+i*.039,.98+i*.05,u)
        z=.78+.13*w+i*.040*rise+.010*i
        y=2.12+.038*math.sin(i*2.11)*rise
        x=.09+math.sin(i*3.7)*.144*rise
        sheet(s,(x,y,z),"open",width=1.04,height=.58,rx=math.pi/2-.028*math.sin(i),ry=.033*rise*math.sin(i),rz=.12*math.sin(i)*rise,
              paper=("ead4b2","fff0d0","eadcc6")[i%3])
    sheet(s,(.07,2.40,.98+.93*w),"folder",width=1.18,height=.43,rx=-.9+.82*w,ry=.08*w,
          rz=math.pi,paper="fff0d0",depth=.039)
    eye=lerp((3.15,6.07,2.54),(2.57,5.63,2.23),ease(0,3.9,u))
    return eye,(.15,1.45,1.01),SHOW,49.,-.013
