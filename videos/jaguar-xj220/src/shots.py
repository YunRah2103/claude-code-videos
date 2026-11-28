"""Blocking, animated props and camera moves for YUB production 003."""
import math
import random

from jaguar import car
from lighting import CARBON, FLOOR, METAL, SOFT_LIGHT
from models import CHROME, CLOTH, EMIT, GRAIN, MATT, person
from props import Prop, case, gavel
from scenes import courtroom, furniture, motor_hall
from studio import ease, lerp, rotation
from vehicle import Group

TEAL=("426b70","c9e1da","ffebbe","55ccff",.017)
SHOW=("4f5370","d9d8ed","ffdf96","adccff",.017)
COURT=("705846","e8d6cc","ffdfa8","abdde1",.015)
ROAD=("7aa4be","b5ccd0","ffdda5","96ecff",.016)
PALE="f4eddb"
DURATION=36.
SHOTS=((0.,"opening"),(3.,"show"),(6.45,"reveal"),(9.,"mechanical"),
       (12.25,"drivetrain"),(16.,"deposit"),(19.4,"court"),(23.,"launch"),
       (25.75,"chase"),(28.55,"record"),(32.,"ending"))


def word(s,value,x,y,z,width,h,colour=PALE):
    Prop(s,(x,y,z)).type(value,(0,0,0),width,h,colour)


def workshop(s):
    s.obj("cube",(0,0,-.101),(78,78,.2),"557478",FLOOR)
    s.obj("cube",(0,4.92,2.5),(22,.23,5.),"224250",CLOTH)
    for i in range(-5,6):
        x=i*1.0
        s.obj("box",(x,4.76,2.5),(.061,.09,4.8),"426271",METAL)
        if i%2==0:
            s.obj("box",(x+.35,4.71,2.92),(.50,.052,2.45),"497689",METAL)
            s.obj("box",(x+.35,4.66,3.98),(.43,.052,.028),"78bdc7",SOFT_LIGHT)
    for z in (.42,1.54,3.91,4.33):
        s.obj("box",(0,4.62,z),(17,.16,.058),"4d8190",METAL)
    for x in (-3.85,-1.91,1.91,3.85):
        s.obj("box",(x,1.7,4.17),(.10,6.5,.061),"a1daca",SOFT_LIGHT)
    for x in (-2.96,2.96):
        s.obj("box",(x,-.4,1.29),(.131,.16,2.58),"c0843e",METAL)
        for y in (-3.4,1.5,3.5):
            s.obj("cube",(x,y,.004),(.09,1.19,.009),"d2ad63")
    word(s,"JAGUAR",-1.48,4.55,2.61,2.08,.39,"acd5cb")


def engine(s,o,cylinders,t,yaw=0.,scale=1.,label=True,explode=0.):
    # Two cylinder banks. The shorter V6 carries one turbo on each side.
    n=cylinders//2
    span=.148*(n-1)
    p=Prop(s,o,z=yaw)
    def part(pos,size,col,kind="box",finish=METAL,rot=None):
        sx,sy,sz=size
        if kind=="cyl":
            sx,sy=sx*.65,sy*.65
        p.box(tuple(v*scale for v in pos),(sx*scale,sy*scale,sz*scale),col,finish,kind,rot)
    part((0,0,-.16),(.38,span+.15,.23),"455866")
    part((0,0,-.29),(.30,span+.05,.085),"293443")
    for side in (-1,1):
        tilt=rotation(y=side*.58)
        part((side*(.225+explode*.13),0,.009),(.183,span+.22,.16),
             "d39b4b" if n==6 else "53ac98",rot=tilt)
        part((side*(.254+explode*.16),0,.076),(.101,span+.183,.045),"bec6c7",rot=tilt)
        for i in range(n):
            y=i*.148-span/2
            x=side*(.17+explode*.125)
            part((x,y,.105+explode*.08),(.115,.115,.185),"9aa8ac","cyl",CHROME,tilt)
            part((x+side*.039,y,.192+explode*(.12+.06*math.sin(t*14+i))),
                 (.099,.099,.044),"253846","cyl",MATT,tilt)
            a=p.p((x*scale,y*scale,-.08*scale))
            b=p.p((side*(.33+explode*.11)*scale,y*scale,-.226*scale))
            s.bar(a,b,.032*scale,"a66e4c",METAL)
        if n==3:
            x=side*(.36+explode*.16)
            part((x,.06,-.09),(.24,.24,.122),"c7a56c","cyl",CHROME,rotation(x=math.pi/2))
            part((x,-.01,-.09),(.124,.124,.044),"405c65","cyl",METAL,rotation(x=math.pi/2))
            for i in range(5):
                a=i*math.tau/5+t*18
                part((x+.041*math.cos(a),-.04,-.09+.041*math.sin(a)),
                     (.039,.025,.013),"b1c9c7","box",METAL,rotation(y=a))
    part((0,-span/2-.083,-.163),(.188,.050,.184),"aab4b5","cyl",CHROME,rotation(x=math.pi/2))
    if label:
        part((0,-span/2-.111,.001),(.282,.02,.146),"1e4652")
        p.type("V12" if n==6 else "V6",(0,(-span/2-.126)*scale,0),.264*scale,.110*scale,PALE)


def trolley(s,x,y,z=0.):
    s.obj("box",(x,y,z+.660),(1.27,.83,.083),"2b5563",METAL)
    s.obj("box",(x,y-.419,z+.652),(1.27,.036,.04),"e4ad53",METAL)
    for dx in (-.52,.52):
        for dy in (-.31,.31):
            s.obj("box",(x+dx,y+dy,z+.35),(.061,.062,.62),"344b5a",METAL)
            s.obj("cyl",(x+dx,y+dy,z+.074),(.13,.13,.075),"28313c",MATT,rotation(y=math.pi/2))


def opening(s,u,t):
    workshop(s)
    car(s,(0,1.18,0),yaw=-.68,concept=True)
    trolley(s,-.08,-1.26)
    s.contacts((0,1.18,2.18,1.05),(-.08,-1.26,1.18,.48),(1.04,.0,.4,.3))
    exit=ease(-.13,1.21,u)
    crane=ease(.15,1.50,u)
    if u<1.36:
        x=-.33-exit*2.40
        z=1.42+.47*exit
        engine(s,(x,-1.31,z),12,t,-.34-.27*exit,1.44)
        for d in (-.23,.23):
            s.bar((x+d,-1.28,z+.25),(x+d,-1.27,4.2),.016,"b5bec4",METAL)
    v_x=1.07-1.16*crane
    v_z=1.43-.35*crane+.052*math.sin((u-1.5)*24)*math.exp(-8*abs(u-1.5))*ease(1.5,1.61,u)
    engine(s,(v_x,-1.40,v_z),6,t,.17-.29*crane,1.18)
    if u<1.83:
        s.bar((v_x,-1.40,v_z+.23),(v_x,-1.40,4.03),.014,"b3c2bd",METAL)
    recoil=ease(-.12,.73,u)-.46*ease(1.63,2.62,u)
    person(s,(1.00+.18*recoil,.19,.16+.12*math.sin(math.pi*ease(.12,.93,u))),t,
           scale=1.04,yaw=-.11,pitch=-.11+.19*crane,lean=.27*recoil,
           pose=("shrug","recoil",recoil),expression="shock",glance=(-.014,-.011))
    if .45<u<1.52:
        for i in range(8):
            p=ease(.48+i*.037,1.34+i*.014,u)
            if 0<p<1:
                x=-.72+(i-3.5)*.062-p*.52
                z=1.82+p*.52-.96*p*p
                s.bar((x,-1.32,z),(x-.06,-1.32,z+.07),.012,"ffcd77",EMIT)
    j=.020*math.sin(24*u)*math.exp(-2.5*u)
    return lerp((1.05,-6.62,2.23),(1.32,-5.45,2.19),ease(0,3,u)),(-.11+.17*ease(.9,2.8,u),-.05,1.27),TEAL,51.,-.028+j


def press(s,x,y,t,scale=1.,yaw=0.):
    person(s,(x,y,0),t,scale=scale,yaw=yaw,smith=True,pose="telescope",expression="smile")
    g=Group(s,(x,y,0),yaw)
    g.obj("box",(.025*scale,-.468*scale,1.495*scale),(.20,.13,.135),"273044",CARBON)
    g.obj("cyl",(.022*scale,-.54*scale,1.505*scale),(.074,.074,.075),"394e65",METAL,rotation(x=math.pi/2))
    if math.sin(t*16)> .84:
        g.obj("orb",(.09*scale,-.55*scale,1.554*scale),(.050,.032,.035),"d9f7f1",EMIT)


def show_set(s):
    motor_hall(s,"63747c",False,5.15)
    s.obj("box",(0,.08,.015),(5.73,4.92,.20),"293544",METAL)
    s.obj("box",(0,.08,.120),(5.63,4.82,.039),"4e6870",METAL)
    s.obj("box",(0,-2.39,.071),(5.56,.045,.051),"a4dcba",SOFT_LIGHT)
    s.obj("box",(0,3.98,2.55),(4.86,.163,1.43),"173b37",CLOTH)
    word(s,"JAGUAR",0,3.884,2.67,3.31,.53,"e7e0c4")
    word(s,"XJ220",0,3.884,2.04,1.40,.27,"91d6ba")
    for x in (-2.61,2.61):
        s.obj("box",(x,3.99,2.43),(.19,.28,1.91),"a88e63",METAL)
        s.obj("box",(x,3.81,2.46),(.079,.073,1.74),"bdf6cf",SOFT_LIGHT)


def show(s,u,t):
    show_set(s)
    s.contacts((0,0,2.1,1.48))
    car(s,(0,.02,.14),yaw=-1.05+.27*u,concept=True)
    for x,y,dt in ((-1.52,2.60,.0),(1.49,2.83,.62),(-2.05,.60,.91)):
        press(s,x,y,t+dt,.83,yaw=-.30 if x<0 else .31)
    lift=ease(-.30,1.22,u)
    # Ribbons rise away from the display. Press flashes are practical set lights.
    for i in range(8):
        x=(i-3.5)*.34
        y=.17+.28*math.sin(i)
        z=1.29+lift*3.52
        s.bar((x,y,z),(x+.19,y+.035,z+.69),.094,"9a565d",CLOTH)
    return lerp((3.76,-5.40,2.21),(2.82,-5.07,2.14),ease(0,3.45,u)),(.05,.1,1.17),SHOW,48.,.02


def reveal(s,u,t):
    show_set(s)
    car(s,(.07,.15,.14),yaw=-.68+.09*u,concept=True)
    s.contacts((0,0,2.1,1.5),(.89,-.16,.32,.25))
    q=ease(.08,1.04,u)
    person(s,(1.16,-.04,.16+.22*math.sin(q*math.pi)),t,scale=1.02,yaw=-.22,
           expression="smile",pitch=-.16,pose=("point","shrug",q))
    for i in range(7):
        p=ease(.18+i*.067,1.50+i*.11,u)
        if 0<p<1:
            x=.62+(i-3)*.105+p*(i-3)*.078
            z=1.89+.90*p-.78*p*p
            s.obj("box",(x,-.08-.30*p,z),(.065,.016,.035),
                  ("e5bc64","66c1a2","e6d4a6")[i%3],METAL,rotation(x=p*9,z=i))
    return lerp((2.27,-5.27,2.01),(2.06,-4.90,2.07),ease(0,2.55,u)),(.17,-.23,1.13),SHOW,47.,-.022


def mechanical(s,u,t):
    workshop(s)
    s.contacts((0,.12,1.8,.72))
    for x,c in ((-.74,12),(.83,6)):
        trolley(s,x,.03)
        engine(s,(x,.025,1.16),c,t,-.31+.61*ease(0,3.25,u),1.63,
               explode=.78*math.sin(math.pi*ease(.22,3.19,u)))
    return lerp((.28,-4.18,2.96),(-.28,-4.05,2.87),ease(0,3.25,u)),(0,.05,1.08),TEAL,49.,.017


def drivetrain(s,u,t):
    workshop(s)
    s.contacts((0,0,1.39,2.15))
    a=ease(.36,1.62,u)
    g=Group(s,(0,0,.02),-.44+.18*u)
    width=.88
    for x in (-width,width):
        g.obj("box",(x,0,.44),(.083,3.57,.082),"74a5a2",METAL)
    for y in (-1.38,1.31):
        front=y<0
        for side in (-1,1):
            x=side*(1.04 if front else .91)
            g.obj("j_tire0" if front else "j_tire1",(x,y,.344),(1,1,1),"242e3c",CARBON)
            g.obj("cyl",(x+side*.120,y,.344),(.246,.246,.034),"aec1c2",CHROME,rotation(y=math.pi/2))
            for i in range(5):
                v=i*math.tau/5+(t*17 if not front else t*17*(1-a))
                g.obj("box",(x+side*.144,y+.15*math.cos(v),.344+.15*math.sin(v)),(.017,.12,.031),
                      "385f64",METAL,rotation(x=v))
        g.bar((-width,y,.39),(width,y,.39),.091,
              "e6ae50" if not front else lerp((.9,.64,.29),(.27,.40,.48),a),METAL,"cyl")
    g.bar((0,1.16,.386),(0,-1.39+a*2.55,.386),.048,"f0ab46",METAL,"cyl")
    engine(s,g.p((0,.58,.87)),6 if u>1.27 else 12,t,-.44+.18*u,1.3)
    marker=-1.35+2.7*((u*1.42)%1)
    if u<1.4 or marker>.40:
        g.obj("orb",(0,marker,.402),(.092,.143,.068),"ffd681",EMIT)
    return lerp((2.49,-4.7,3.66),(2.96,-3.45,4.25),ease(0,3.75,u)),(.05,.02,.60),TEAL,48.,.012


def deposit(s,u,t):
    motor_hall(s,"a6a28e",False,4.15)
    furniture(s,0,0,2.78,1.09,.94,"976950")
    s.contacts((0,.01,1.23,.5),(-.62,.67,.32,.25),(.72,.73,.32,.25))
    q=ease(.13,.85,u)
    case(s,(-.37,.02,.94),.83,-.15,1.15*q)
    person(s,(-.57,.57,0),t,scale=1.05,yaw=-.13,pitch=.22-.25*q,expression="shock",pose=("form","recoil",q))
    person(s,(.68,.73,0),t+1,scale=1.02,yaw=.23,smith=True,expression="wry",pose="form")
    for i in range(13):
        p=ease(.33+i*.048,1.52+i*.049,u)
        x=-.35+(i-6)*.088*p
        y=-.05-.29*p+.15*math.cos(i)*p
        z=1.029+i*.015+.72*math.sin(math.pi*.87*p)
        s.obj("box",(x,y,z),(.20,.088,.026),"95b091",CLOTH,rotation(x=p*(1+i%4),z=i*.32))
        s.obj("box",(x,y,z+.012),(.037,.085,.026),"e5dfb9",GRAIN,rotation(x=p*(1+i%4),z=i*.32))
    p=Prop(s,(.48,-.23,1.26),x=-.19,z=-.10)
    p.box((0,0,0),(.75,.016,.55),"e5deca",GRAIN)
    p.type("1990 BROCHURE",(0,-.013,.12),.68,.07,"2d5350")
    p.type("TWIN-TURBO V6",(0,-.013,-.042),.68,.105,"294139")
    return lerp((.75,-3.81,2.46),(.27,-3.40,2.31),ease(0,3.4,u)),(.02,.16,1.20),SHOW,43.,-.025


def court(s,u,t):
    courtroom(s)
    s.contacts((0,.1,1.31,.50),(-.69,.55,.36,.25))
    a=ease(.18,.89,u)-ease(1.04,1.16,u)
    hit=ease(1.07,1.28,u)
    person(s,(.28,2.50,.32),t,scale=.99,yaw=-.13,smith=True,expression="annoyed",
           reach_targets=((- .39,-.39,1.12),(.39,-.40,1.09+.47*a)))
    person(s,(-.60,.51,0),t,scale=1.02,yaw=.19,expression="shock",
           pose=("form","recoil",hit),pitch=-.17*hit,lean=.21*hit)
    gavel(s,(.72,1.97,1.48+.51*a),rx=-.19+.66*a,rz=-.18,scale=1.24)
    for i in range(7):
        p=ease(1.10+i*.021,2.47+i*.081,u)
        if p:
            s.obj("box",(-.48+(i-3)*.16*p,.04-.51*p,1.019+.61*math.sin(2.82*p)),
                  (.265,.027,.331),"eee3ce",GRAIN,rotation(x=1.5-2*p,y=.1*i*p,z=.23*i*p))
    # One unaddressed background gag: a tiny crowned pigeon in the public gallery.
    x,y,z=-1.33,2.72,1.46
    s.obj("facet",(x,y,z+.12),(.115,.085,.133),"7e8698")
    s.obj("orb",(x,y-.064,z+.254),(.064,.063,.070),"aab4c5")
    s.obj("orb",(x,y-.123,z+.242),(.019,.031,.015),"e79259")
    s.obj("cyl",(x,y-.065,z+.325),(.119,.119,.037),"efc05c",METAL)
    for i in (-1,0,1):
        s.obj("cone",(x+i*.033,y-.070,z+.364),(.037,.042,.074),"ffce58",METAL)
    s.obj("orb",(x+.033,y-.117,z+.269),(.010,.008,.011),"233341")
    shake=.027*math.sin((u-1.15)*44)*math.exp(-6*abs(u-1.15))*hit
    return lerp((1.02,-4.25,2.51),(.54,-3.80,2.38),ease(0,3.6,u)),(.03,.75,1.33),COURT,44.,shake


rng=random.Random(220)
HILLS=tuple((side*rng.uniform(25,64),rng.uniform(-105,70),rng.uniform(5,17),
             rng.uniform(12,25),rng.uniform(9,34),rng.choice(("627f89","9a9690","738f8f","9d9d91")))
            for side in (-1,1) for _ in range(27))


def track(s,travel,offset=0.):
    s.obj("cube",(0,0,-.179),(138,150,.31),"9b8972",FLOOR)
    s.obj("cube",(0,0,-.102),(7.66,170,.2),"414e5b",FLOOR)
    for x in (-3.49,3.49):
        s.obj("cube",(x,0,.002),(.065,134,.009),"e8dcc4")
        s.obj("box",(x*1.19,0,.28),(.08,144,.09),"8c9ea0",METAL)
        for j in range(-9,10):
            y=j*5.7+travel%5.7
            s.obj("box",(x*1.19,y,.13),(.092,.094,.27),"51616a",METAL)
    for j in range(-12,13):
        y=j*4.9+travel%4.9
        s.obj("cube",(0,y,.003),(.093,2.28,.011),"ecdabd")
        s.obj("cube",((-1 if j%2 else 1)*3.70,y,.003),(.18,2.4,.011),"bc7664")
    for x,y,z,w,d,col in HILLS:
        yy=(y+travel*.25+80)%170-90
        s.obj("facet",(x+offset,yy,-.32),(w,d,z),col)
    for i in range(-3,4):
        for j in range(2):
            x=(-1 if j else 1)*(7.2+1.65*(i%3))
            y=i*13.7+travel%13.7
            s.obj("facet",(x,y,.26),(1.24,1.63,.62),"8e866b")
            s.obj("facet",(x+.45,y+.41,.32),(.69,.48,.78),"68796c")


def launch(s,u,t):
    q=ease(0,2.7,u)
    y=1.50-3.15*q
    travel=3*u+8*u*u
    track(s,travel)
    s.contacts((-.06,y,1.10,2.20))
    car(s,(-.06,y,0),yaw=-.052,spin=t*29+u*u*13,lamps=True)
    for i in range(16):
        p=ease(i*.028,1.54+i*.069,u)
        if p<.97:
            x=(i%2-.5)*1.79+math.sin(i*5)*p*.57
            s.obj("facet",(x,y+1.01+p*3.21,.18+p*.52),(.13+p*.71,.20+p*.79,.19+p*.50),
                  ("a0aaa6","928e81","c9bda0")[i%3])
    eye=lerp((-2.98,-5.27,1.21),(-2.21,-4.17,.80),q)
    return eye,(-.05,y,.69),ROAD,48.,-.021+.012*math.sin(u*29)


def chase(s,u,t):
    travel=46+u*48+u*u*6
    track(s,travel)
    x=.32*math.sin(1.8*u)
    s.contacts((x,0,1.07,2.26))
    car(s,(x,0,0),yaw=.055*math.cos(1.8*u),spin=t*73+u*u*7,lamps=True)
    for i in range(18):
        sign=-1 if i%2 else 1
        x1=sign*(2.01+(i%7)*.18)
        y=(i*3.65+travel)%49-28
        s.bar((x1,y,.045),(x1,y+1.17+i%3*.80,.045),.012,"d3d9ca",SOFT_LIGHT)
    return lerp((-3.20,4.35,1.06),(-2.16,5.19,1.32),ease(0,2.80,u)),(x,-.18,.59),ROAD,48.,.034-.052*ease(0,2.80,u)


def record(s,u,t):
    travel=209+u*68
    track(s,travel,.38)
    x=-.18+.34*math.sin(u*1.45)
    s.contacts((x,.08,1.05,2.19))
    car(s,(x,.08,0),yaw=-.07+u*.043,spin=t*103,lamps=True)
    return lerp((3.23,-4.65,1.39),(2.11,-4.07,1.08),ease(0,3.45,u)),(.12,-.11,.57),ROAD,47.,-.043+.063*ease(0,3.45,u)


def ending(s,u,t):
    track(s,0)
    car(s,(-.26,1.00,0),yaw=-.98,lamps=True)
    s.contacts((-.26,1.,2.01,1.32),(.33,-.48,.39,.25))
    surprise=ease(.06,.73,u)
    shrug=ease(1.22,2.20,u)
    x=.31+.022*math.sin(u*11)*math.exp(-u)
    person(s,(x,-.48,0),t,scale=1.16,yaw=.12,pitch=.13-.26*surprise,
           lean=.08-.21*shrug,pose=("point","shrug",shrug),expression="wry" if u>1.40 else "shock")
    for i in range(9):
        z=1.73+i*.035+.53*math.sin((i+u)*1.47)
        x1=-.21-1.05*ease(-.15,.91,u)-i*.035
        p=ease(i*.025,1.32+i*.052,u)
        if p<.98:
            s.obj("box",(x1,-.40-i*.009,z),(.058,.008,.058),"d1aa67",METAL,rotation(y=i+u*13))
    return lerp((1.23,-4.41,2.10),(.80,-3.70,1.96),ease(0,4,u)),(.18,-.10,1.20),ROAD,46.,-.026
