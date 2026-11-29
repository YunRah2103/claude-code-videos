"""Action-driven cuts for the Porsche 959 customs story."""
import math
import random

from lighting import FLOOR, METAL, SOFT_LIGHT
from models import CLOTH, EMIT, GRAIN, person
from props import Prop, ink_stamp, text_mesh
from scenes import courtroom, furniture, oddity
from studio import ease, lerp, rotation
from vehicle959 import car

PORT = ("547f92","c4d8da","ffd6af","68d0dd",.021)
STORE = ("375460","98bdc5","ffba80","45bdd0",.022)
OFFICE = ("68505b","edd0b2","ffdc99","acd8ff",.013)
ROAD = ("6fa2b1","eac6a5","ffdaa5","7ed3ef",.015)
CUTS = ((0.,"opening"),(.13,"reject"),(.48,"barrier_drop"),(1.43,"impact"),(3.,"reveal"),(4.38,"certificate"),
        (6.33,"warehouse"),(8.14,"waiting"),(9.82,"petition"),
        (11.70,"stamps"),(13.23,"gate"),(15.30,"launch"),(17.43,"tracking"),
        (19.12,"receipt"),(20.93,"punchline"))
DURATION = 22.5
STAMP_TIMES = (12.00,12.37,12.72,13.16)
WORDS = ("US CUSTOMS","REJECTED","US SAFETY","CERTIFICATE","SHOW OR DISPLAY",
         "1999","1996","1997","1998","IMPORT APPLICATION")
RNG = random.Random(959)
BILLS = [(RNG.uniform(-1.25,1.4), RNG.uniform(.27,1.17),
          RNG.uniform(-.57,.74), RNG.uniform(-2,2)) for _ in range(25)]
DUST = [(RNG.uniform(-2.6,2.6), RNG.uniform(-2.7,3.7),
         RNG.uniform(.18,2.6), RNG.uniform(.009,.029)) for _ in range(40)]
RIDGES = [(s*RNG.uniform(11,28),RNG.uniform(-50,50),RNG.uniform(2,10),
           RNG.uniform(4,15),RNG.uniform(5,18)) for s in (-1,1) for _ in range(14)]


def register(s):
    for word in WORDS:
        s.mesh("letter_"+word,text_mesh(word)[0])


def sign(s, word, pos, size, bg, ink="f8ebd7", tilt=0):
    width,height = size
    p = Prop(s,pos,y=tilt)
    p.box((0,0,0),(width,.065,height),bg,GRAIN)
    p.type(word,(0,-.036,0),width*.86,height*.62,ink)


def port(s, light=False):
    s.obj("cube",(0,0,-.105),(50,65,.20),"546877",FLOOR)
    s.obj("cube",(0,-1,.004),(.079,13,.010),"b6c7bf")
    for x in (-2.81,2.81):
        s.obj("cube",(x,0,.004),(.095,22,.010),"e6b269")
    for i in range(5):
        s.obj("cube",((i-2)*.52,-2.94,.009),(.31,.54,.01),"d7c8a5")
    for bx,by,col in ((-5.20,4.90,"a75948"),(-5.25,8.2,"4c827f"),(4.88,7.2,"287789"),(4.94,10.0,"8b604f")):
        s.obj("box",(bx,by,1.22),(3.46,2.87,2.45),col,METAL)
        for i in range(14):
            s.obj("box",(bx+(i-6.5)*.236,by-1.45,1.2),(.046,.07,2.25),col)
        s.obj("box",(bx,by-1.48,2.40),(3.50,.088,.085),"d1af83")
    for x,y in ((-3.52,5.1),(3.14,4.8)):
        s.bar((x,y,.05),(x,y,4.8),.065,"758893",METAL)
        s.bar((x,y,4.8),(x-.54,y,4.8),.056,"a3a5a0",METAL)
        s.obj("box",(x-.57,y,4.76),(.35,.20,.065),"ffe1a8",SOFT_LIGHT)
    s.obj("box",(2.52,.57,.67),(1.54,1.22,1.35),"3e6774",METAL)
    s.obj("box",(2.52,.57,2.67),(1.85,1.56,.16),"264450",METAL)
    for x in (1.78,3.25):
        for y in (-.02,1.14):
            s.obj("box",(x,y,1.98),(.077,.077,1.30),"5e939b")
    s.obj("box",(2.52,1.16,1.98),(1.55,.071,1.25),"355260")
    sign(s,"US CUSTOMS",(2.52,-.28,2.69),(1.79,.26),"254754")
    s.bar((-1.43,3.10,.05),(-1.43,3.10,2.45),.080,"6c8290",METAL)
    s.bar((1.52,3.10,.05),(1.52,3.10,2.45),.080,"6c8290",METAL)
    sign(s,"US CUSTOMS",(.045,3.10,2.42),(2.98,.42),"243f54")
    s.obj("box",(2.51,-.14,1.38),(1.56,.28,.12),"97a7a6",METAL)
    s.obj("soft",(1.84,-1.62,.55),(.29,.42,1.07),"d09643",METAL)
    s.obj("orb",(1.84,-1.65,1.16),(.118,.118,.118),"61de9c" if light else "eb433b",EMIT)


def barrier(s, angle):
    p=Prop(s,(1.84,-1.63,1.035),y=angle)
    p.box((-1.70,0,0),(3.40,.135,.137),"faead3",METAL)
    for i in range(8):
        p.box((-.15-i*.42,-.073,0),(.178,.018,.135),"dd3636")
    p.box((-.04,0,.018),(.18,.185,.181),"584e46",METAL)


def bill(s, pos, ax, ay, az, size=.22, stack=False):
    p=Prop(s,pos,ax,ay,az)
    p.box((0,0,0),(size,.033 if stack else .013,size*.48),"b5d484",GRAIN)
    p.box((0,-.018,0),(size*.24,.006,size*.48),"e8d79e")
    p.box((-.29*size,-.018,0),(.13*size,.006,size*.21),"628b54")


def money(s, u, x, y, z):
    for i,(dx,rise,dy,spin) in enumerate(BILLS):
        travel=max(0.,u-.29-i*.009)
        if travel == 0:
            bill(s,(x+(i%3-1)*.20,y+(i%2)*.12,z+(i//6)*.064),
                 1.44,0,(i%4-2)*.15,.31,True)
        elif travel<1.85:
            bill(s,(x+dx*travel,y+dy*travel,
                    max(.035,z+(rise*3.5+.4)*travel-2.58*travel**2)),
                 1.44+spin*6*travel,spin*travel,spin*5*travel,.21)


def officer(s, t, hit=0.):
    person(s,(2.47,.47,.30),t,scale=1.08,smith=True,expression="annoyed",
           reach_targets=((- .35,-.56,.99),(.24,-.59,1.15+hit)))
    ink_stamp(s,(2.73,-.18,1.45+hit),rx=hit*.55)


def opening(s,u,t):
    port(s)
    y=1.72-.86*ease(0,.55,u)
    car(s,(.03,y,0),yaw=-.28,spin=u*4,lamps=True)
    s.contacts((.03,y,1.05,2.05),(-1.34,-.80,.39,.42))
    hit=ease(.36,.59,u)
    barrier(s,.68*(1-hit)+.09*math.sin((u-.59)*36)*math.exp(-7*max(0,u-.59))*hit)
    officer(s,t,.62*(1-ease(0,.19,u)))
    person(s,(-1.34,-.80,0),t,scale=1.18,yaw=.23,pitch=-.18*hit,
           pose=("form","recoil",ease(.52,.89,u)),lean=.22*hit,expression="shock")
    money(s,u-.26,-1.25,-1.36,1.31)
    return lerp((-.70,-6.82,2.75),(-.63,-6.37,2.65),ease(0,1.4,u)),(-.26,.25,1.20),PORT,53.,-.015+.026*math.sin(u*43)*math.exp(-5*abs(u-.59))*hit


def reject(s,u,t):
    port(s)
    lift=.66*(1-ease(.015,.14,u))+.11*ease(.20,.36,u)
    officer(s,t,lift)
    impact=ease(.13,.17,u)
    shake=.043*math.sin((u-.15)*61)*math.exp(-8*abs(u-.15))*impact
    return ((2.69,-2.55,2.17),(2.53,-.05,1.67),PORT,47.,.029+shake)


def barrier_drop(s,u,t):
    return opening(s,t,t)


def impact(s,u,t):
    port(s)
    car(s,(.03,.89,0),yaw=-.28,lamps=True)
    barrier(s,0.)
    officer(s,t)
    person(s,(-1.53,-1.56,0),t,scale=1.22,yaw=.23,pitch=.17-.22*ease(0,1.5,u),
           pose=("recoil","shrug",ease(.13,1.35,u)),lean=.10,expression="shock")
    money(s,t-.26,-1.51,-2.03,1.27)
    s.contacts((.03,.89,1.1,2.1),(-1.53,-1.56,.40,.48))
    return lerp((-2.64,-4.98,1.79),(-2.29,-4.51,1.70),ease(0,1.6,u)),(-.88,-.12,1.02),PORT,52.,.018


def reveal(s,u,t):
    port(s)
    car(s,(0,.20,0),yaw=.13,lamps=True)
    s.contacts((0,.20,1.13,2.16))
    return lerp((-2.90,-4.83,1.37),(-1.49,-4.08,1.05),ease(0,1.38,u)),(-.04,.10,.60),PORT,45.,-.044


def certificate(s,u,t):
    port(s)
    car(s,(.13,1.54,0),yaw=-.58)
    s.contacts((.13,1.54,1.15,1.83))
    p=Prop(s,(.02,-1.57,1.15+1.66*(1-ease(-.07,.29,u))),x=-.06,y=-.13+.08*ease(.1,1.2,u))
    p.box((0,0,0),(1.36,.048,1.80),"f5dbaf",GRAIN)
    p.type("US SAFETY",(0,-.027,.674),1.14,.174,"354758")
    p.type("CERTIFICATE",(0,-.027,.435),1.14,.139,"526475")
    for i in range(6):
        p.box((-.07,-.027,.21-i*.18),(1.18-(i%3)*.18,.004,.016),"9a9490")
    if u>=.58:
        p.type("REJECTED",(0,-.037,-.22),1.24,.29,"cb272d")
    return (.23,-5.22,2.04),(.04,-.26,1.03),PORT,48.,.033*math.sin(u*37)*math.exp(-7*abs(u-.58))


def store(s,t):
    s.obj("cube",(0,0,-.10),(18,25,.19),"425460",FLOOR)
    s.obj("box",(0,4.79,2.37),(15,.21,4.75),"314952",METAL)
    for i in range(-15,16):
        s.obj("box",(i*.52,4.6,2.30),(.041,.14,4.62),"42636b",METAL)
    for x in (-4.1,4.1):
        for y in (-1.7,1.2,3.5):
            s.obj("box",(x,y,1.36),(1.15,1.05,2.72),"53615a")
            for z in (.60,1.48,2.48):
                s.obj("box",(x,y,z),(1.21,1.1,.080),"ba875a",METAL)
                s.obj("box",(x,y-.44,z+.27),(.93,.13,.39),"987556",GRAIN)
        s.obj("box",(x*.59,1.4,3.69),(.27,5.05,.08),"abd7d8",SOFT_LIGHT)
    for i,(x,y,z,r) in enumerate(DUST):
        s.obj("orb",(x+.14*math.sin(t*1.2+i),y,z+.12*math.sin(t*.9+i)),(r,r,r),"bbaa8a")


def warehouse(s,u,t):
    store(s,t)
    car(s,(-.40,.50,0),yaw=-.56)
    s.contacts((-.40,.50,1.34,2.01),(.98,.25,.43,.44))
    person(s,(.98,.25,0),t,expression="wry",pitch=.16+.18*ease(.13,1.2,u),
           pose=("form","idle",ease(.17,1.42,u)))
    return lerp((2.10,4.11,1.54),(2.97,3.42,1.85),ease(0,1.8,u)),(-.14,.39,.81),STORE,50.,.021


def waiting(s,u,t):
    store(s,t)
    car(s,(-.54,.79,0),yaw=-.72)
    s.contacts((-.54,.79,1.38,1.80),(.47,-.61,.46,.39))
    person(s,(.58,-.53,0),t,yaw=-.20,pitch=.26-.41*ease(.12,.95,u),
           pose=("form","shrug",ease(.17,1.16,u)),expression="annoyed")
    k=min(int(u/.49),2)
    sign(s,("1996","1997","1998")[k],(-.67,-.98,1.56),(1.17,.77),"ead7b4",
         "344956",.38*math.sin((u% .49)*math.tau/.49))
    return lerp((.26,-5.22,2.16),(.17,-4.95,1.96),ease(0,1.68,u)),(-.18,.09,1.),STORE,46.,-.018


def papers(s, x, y, z, n, t):
    for i in range(n):
        c=("f4dfb9","dccbab","f5ecd3","e0b987")[i%4]
        s.obj("box",(x+.07*math.sin(i+t*4),y+.052*math.cos(i),z+i*.033),
              (.79+(i%2)*.11,.54,.026),c,GRAIN,rotation(z=.19*math.sin(i)))


def petition(s,u,t):
    courtroom(s,desk=False)
    furniture(s,0,.26,3.07,1.17,z=.94)
    q=ease(.16,1.23,u)
    for i,x in enumerate((-1.11,-.45,.22)):
        person(s,(x-.25*(1-q),.91,0),t,smith=i==2,wrestler=i==1,
               expression="annoyed",pose=("form","recoil",.45*q),lean=-.13*q)
    papers(s,-.80+.95*q,.30-.51*q,.991,27,t)
    sign(s,"IMPORT APPLICATION",(-.80+.95*q,-.02-.51*q,1.94),(1.00,.28),"e3c29c","5b3d37",-.08)
    oddity(s)
    s.contacts((0,.26,1.20,.54))
    return lerp((1.38,-3.91,2.52),(.71,-3.60,2.30),q),(-.13,.34,1.38),OFFICE,48.,-.025


def stamps(s,u,t):
    courtroom(s,desk=False)
    furniture(s,0,.29,2.7,1.15,z=.93)
    hit=sum(math.exp(-48*abs(t-x)) for x in STAMP_TIMES)
    papers(s,-.82,.25,.99,18,t)
    p=Prop(s,(.31,-.08,1.09),x=-1.12,y=-.03)
    p.box((0,0,0),(.95,.042,.74),"f6e6c9",GRAIN)
    p.type("SHOW OR DISPLAY",(0,-.026,.125),.87,.10,"294958")
    for j, when in enumerate(STAMP_TIMES):
        if t>=when:
            p.box((-.31+j*.20,-.027,-.095),(.139,.006,.09),
                  "246f65" if j==3 else "a7423a",GRAIN,rot=rotation(y=.14*j))
    lift=.25+.42*abs(math.sin((t-12)*8))-.24*hit
    person(s,(.56,.84,0),t,smith=True,yaw=-.18,expression="annoyed",
           reach_targets=((- .31,-.47,1.04),(.14,-.63,1.12+lift)))
    ink_stamp(s,(.52,.04,1.14+lift))
    return lerp((.64,-2.45,2.51),(.39,-2.15,2.47),ease(0,2,u)),(.09,.06,1.38),OFFICE,46.,.036*hit


def gate(s,u,t):
    port(s,True)
    p=ease(.56,1.29,u)
    barrier(s,1.42*p)
    car(s,(-.24,1.28-.45*p,0),yaw=-.10,spin=p*.7,lamps=True)
    s.contacts((-.24,1.23-.45*p,1.02,2.15))
    return lerp((.80,-5.28,1.68),(1.04,-4.87,1.43),p),(-.11,.15,.78),PORT,46.,-.028


def launch(s,u,t):
    port(s,True)
    barrier(s,1.42)
    y=.83-5.9*(u/2.14)**1.52
    car(s,(-.24,y,0),yaw=-.10+u*.25,spin=u*u*10,lamps=True)
    s.contacts((-.24,y,1.12,2.1))
    for i,(x,_,dy,_) in enumerate(BILLS[:13]):
        q=ease(i*.019,1.14+i*.025,u)
        if q<.995:
            scale=.06+.37*q
            s.obj("facet",(x*.66,y+1.53+q*3.3,.10+.29*q+dy*.04),
                  (scale,scale*1.42,scale*.77),"939b92")
    return lerp((2.56,-5.85,1.48),(2.10,-6.45,1.05),ease(0,1.85,u)),(-.27,y-.32,.59),PORT,49.,-.067+.047*ease(.75,1.9,u)


def road(s, travel):
    s.obj("cube",(0,0,-.16),(100,135,.28),"897c6c",FLOOR)
    s.obj("cube",(0,0,-.099),(6.58,135,.193),"3b4859",FLOOR)
    for x in (-3.10,3.10):
        s.obj("cube",(x,0,.003),(.062,117,.007),"f1d8a0")
    for i in range(-11,11):
        y=i*5.6+travel%5.6
        s.obj("cube",(.08,y,.006),(.085,2.52,.010),"ead0a0")
        for sign in (-1,1):
            s.obj("box",(sign*3.61,y,.36),(.073,.08,.67),"b1a48c",METAL)
            s.obj("box",(sign*3.61,y+.003,.60),(.077,.082,.072),"c27a57")
    for i,(x,y,z,w,d) in enumerate(RIDGES):
        s.obj("facet",(x,(y+travel*.27)%105-52,-.09),(w,d,z),
              ("657e79","8e867a","b09071","9a8475")[i%4])


def tracking(s,u,t):
    travel=44+u*38
    road(s,travel)
    x=.22*math.sin(u*2)
    car(s,(x,0,0),yaw=.09,spin=t*34)
    s.contacts((x,0,1.08,2.07))
    return lerp((-3.14,4.17,1.19),(-2.52,3.67,.99),ease(0,1.75,u)),(x,.02,.58),ROAD,47.,-.020


def scroll(s,u,origin,length):
    p=Prop(s,origin,x=.046,y=-.10)
    for i in range(15):
        v=i/14
        z=-v*length
        y=.205*math.sin(v*9-u*8)*v
        p.box((.05*math.sin(v*12-u*8),y,z),(.57,.023,length/14+.012),"f8dfb0",GRAIN)
        if i%2==1:
            p.box((-.04,y-.016,z),(.36,.006,.013),"a39485")
    p.box((0,0,.047),(.635,.076,.09),"c9945d",METAL)


def receipt(s,u,t):
    road(s,0)
    car(s,(-.27,1.47,0),yaw=-.75,lamps=True)
    s.contacts((-.27,1.47,1.59,1.83),(.59,-.59,.40,.45))
    lift=ease(.06,.72,u)
    person(s,(.59,-.59,.04+.091*math.sin(lift*math.pi)),t,scale=1.20,
           reach_targets=((- .36,-.38,1.37+.17*lift),(.29,-.21,1.36+.29*lift)),
           pitch=-.12*lift,expression="wry",lean=-.17*lift)
    scroll(s,u,(.15,-1.06,1.76+.20*lift),.32+1.89*ease(.12,1.52,u))
    return lerp((.69,-4.53,2.05),(.80,-4.92,2.22),lift),(.14,.13,1.02),ROAD,48.,-.016


def punchline(s,u,t):
    road(s,0)
    car(s,(-.53,1.51,0),yaw=-.63,lamps=True)
    s.contacts((-.53,1.51,1.42,1.94),(.71,-.72,.41,.42))
    wobble=ease(0,.56,u)
    person(s,(.70,-.72,.03+.12*math.sin(wobble*math.pi)),t,scale=1.23,yaw=.12,
           reach_targets=((- .39,-.42,1.50),(.46,-.24,1.60+.18*wobble)),
           expression="wry",pitch=-.12+.24*wobble,lean=-.19)
    scroll(s,u+1.42,(.21,-1.22,1.91),2.50)
    return lerp((-.32,-4.84,2.15),(-.13,-4.58,2.05),ease(0,1.61,u)),(.27,-.02,1.13),ROAD,52.,.023
