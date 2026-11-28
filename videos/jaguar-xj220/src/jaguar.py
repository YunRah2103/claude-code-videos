"""XJ220 bodywork, closed pop-up lamp covers and six-cylinder drivetrain."""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator

from lighting import CARBON, METAL, PAINT, TINTED_GLASS, TIRE
from models import CHROME, EMIT, MATT
from props import Prop, text_mesh
from studio import quad, rotation
from vehicle import Group, patch, tessellate, tire_mesh

AXLES = (-1.41, 1.23)
RADII = (.344, .354)
SILVER = "91aba8"
BRITISH_GREEN = "1d5146"
BLACK = "172431"
BODY = np.array((
    (-2.43,.817,.352,.369),(-2.355,.946,.377,.407),(-2.19,.979,.423,.475),
    (-1.89,.999,.487,.575),(-1.51,1.002,.556,.708),(-1.23,.994,.597,.727),
    (-.84,.967,.626,.661),(-.38,.925,.649,.627),(.05,.912,.637,.613),
    (.39,.945,.619,.622),(.77,.980,.606,.650),(1.19,.999,.618,.717),
    (1.55,.991,.631,.733),(1.90,.964,.619,.700),(2.21,.923,.584,.649),
    (2.40,.871,.566,.620),(2.43,.848,.559,.606),
))
CABIN = np.array((
    (-1.035,.653,.617,.632),(-.80,.630,.637,.747),(-.49,.599,.647,.932),
    (-.20,.572,.639,1.078),(.12,.537,.628,1.147),(.42,.514,.613,1.125),
    (.73,.496,.608,1.033),(1.04,.477,.612,.923),(1.36,.442,.623,.803),
    (1.69,.400,.628,.719),(1.92,.370,.613,.642),(2.00,.354,.604,.616),
))
shell = PchipInterpolator(BODY[:,0], BODY[:,1:], axis=0)
glass = PchipInterpolator(CABIN[:,0], CABIN[:,1:], axis=0)


def deck(y,u,side):
    w,z,fender=shell(y)
    return np.array((side*w*u,y,z+(fender-z)*u**2.7))


def sill(y):
    z=.135
    for centre,r in zip(AXLES,RADII):
        d=abs(y-centre)
        r+=.029
        if d<r:
            z=max(z,r-.03+math.sqrt(r*r-d*d))
    return z


def sidewall(y,v,side):
    w,_,fender=shell(y)
    return np.array((side*w*(1-.118*v**2),y,fender+(min(fender-.005,sill(y))-fender)*v))


def canopy(y,u,side):
    w,z,peak=glass(y)
    return np.array((side*w*u,y,peak-(peak-z)*u**2.85))


def register(s):
    ys=sorted({*np.linspace(-2.43,2.43,72),*BODY[:,0],
               *(y+sign*(r+.029)+d for y,r in zip(AXLES,RADII) for sign in (-1,1)
                 for d in (-.003,0,.003))})
    for n,r in enumerate(RADII):
        s.mesh(f"j_tire{n}",tire_mesh(r,.245 if n==0 else .306))
    for side in (-1,1):
        for key,fn,cuts,normal in (
            ("deck",deck,11,(side*.16,0,1)),("side",sidewall,8,(side,0,0)),
        ):
            s.mesh(f"j_{key}{side}",tessellate(lambda y,u:fn(y,u,side),ys,np.linspace(0,1,cuts),normal))
        for name,a,b,lo,hi in (
            ("windscreen",-1.035,-.19,0,1),("roof",-.19,.46,0,.76),
            ("window",-.19,.46,.76,1),("hatch",.46,2.,0,1),
        ):
            s.mesh(f"j_{name}{side}",tessellate(lambda y,u:canopy(y,u,side),
                   np.linspace(a,b,22),np.linspace(lo,hi,12),(side*.32,0,1)))
        for name,coords,up in (
            ("lamp_frame",((-2.295,.60),(-2.285,.936),(-1.850,.942),(-1.793,.704)),.009),
            ("lamp",((-2.281,.615),(-2.272,.921),(-1.868,.925),(-1.818,.710)),.014),
        ):
            s.mesh(f"j_{name}{side}",patch([deck(y,u,side)+(0,0,up) for y,u in coords],(0,0,1)))
        intake=[np.asarray(sidewall(y,v,side))+(side*.016,0,0)
                for y,v in ((.23,.75),(.52,.23),(.78,.21),(.70,.57),(.53,.68),(.31,.79))]
        s.mesh(f"j_intake{side}",patch(intake,(side,0,0)))
        for n,(y,r) in enumerate(zip(AXLES,RADII)):
            inner=[]
            for a,b in zip(np.linspace(0,math.pi,37),np.linspace(0,math.pi,37)[1:]):
                def edge(t,inset):
                    yy=y+(r+.029)*math.cos(t)
                    p=sidewall(yy,1,side)
                    return (p[0]-side*inset,yy,p[2]-.003)
                quad((edge(a,0),edge(b,0),edge(b,.12),edge(a,.12)),inner)
            s.mesh(f"j_arch{side}{n}",inner)
    for name,y,d in (("nose",-2.43,-1),("tail",2.43,1)):
        data=[]
        w,z,edge=shell(y)
        for a,b in zip(np.linspace(-1,1,25),np.linspace(-1,1,25)[1:]):
            def p(u,v):
                bottom=.151+.035*abs(u)
                return (w*u*(1-.08*v),y-d*.045*v,(z+(edge-z)*abs(u)**2.7)*(1-v)+bottom*v)
            quad((p(a,0),p(a,1),p(b,1),p(b,0)) if d>0 else
                 (p(b,0),p(b,1),p(a,1),p(a,0)),data)
        s.mesh("j_"+name,data)
    for word in ("JAGUAR","XJ220","V12","V6","1988","1990 BROCHURE","TWIN-TURBO V6","£50,000","DEPOSIT"):
        s.mesh("letter_"+word,text_mesh(word)[0])


def car(s, origin=(0,0,0), yaw=0, *, concept=False, spin=0., lamps=False, colour=None):
    g=Group(s,origin,yaw)
    paint=colour or (BRITISH_GREEN if concept else SILVER)
    shape=(1,1.055 if concept else 1,1)
    for name in ("nose","tail"):
        g.obj("j_"+name,(0,0,0),shape,paint,PAINT)
    for sign in (-1,1):
        for name in ("deck","side","roof","lamp"):
            g.obj(f"j_{name}{sign}",(0,0,0),shape,paint,PAINT)
        for name in ("windscreen","window","hatch"):
            g.obj(f"j_{name}{sign}",(0,0,0),shape,"102b37",TINTED_GLASS)
        for name in ("lamp_frame","intake"):
            g.obj(f"j_{name}{sign}",(0,0,0),shape,BLACK,CARBON)
        g.bar((sign*.605,-.39,.806),(sign*.728,-.385,.773),.037,paint,PAINT)
        g.obj("soft",(sign*.739,-.380,.781),(.165,.24,.097),paint,PAINT)
        for n,(y,r) in enumerate(zip(AXLES,RADII)):
            g.obj(f"j_arch{sign}{n}",(0,0,0),shape,BLACK,CARBON)
            x=sign*(.866 if n==0 else .820)
            y*=shape[1]
            g.obj(f"j_tire{n}",(x,y,r),(1,shape[1],1),"171923",TIRE)
            face=x+sign*(.108 if n==0 else .143)
            wheel=rotation(y=math.pi/2)
            g.obj("cyl",(face,y,r),(r*.835,r*.835,.036),"a0a9ad",CHROME,wheel)
            g.obj("cyl",(face+sign*.020,y,r),(r*.791,r*.791,.020),"4e6068",METAL,wheel)
            g.obj("cyl",(face+sign*.038,y,r),(r*.741,r*.741,.030),"b3bec0",CHROME,wheel)
            for i in range(5):
                a=i*math.tau/5+spin
                g.obj("box",(face+sign*.054,y+r*.417*math.cos(a),r+r*.417*math.sin(a)),
                      (.013,.15,.037),"35454e",METAL,rotation(x=a+.42))
            g.obj("cyl",(face+sign*.055,y,r),(.047,.047,.028),"983d43",METAL,wheel)
        back=2.415*shape[1]
        g.obj("box",(sign*.573,back,.445),(.497,.041,.148),"252c39",CARBON)
        for col,z,h in (("bd2937",.466,.058),("d28047",.417,.028)):
            g.obj("box",(sign*.586,back+.026,z),(.434,.033,h),col,(0.,.31,0.,.42))
        g.obj("cyl",(sign*.72,back-.04,.214),(.064,.053,.184),"8f9ca8",CHROME,rotation(x=math.pi/2))
        front=-2.432*shape[1]
        g.obj("box",(sign*.681,front+.009,.233),(.287,.058,.073),"d8e5e1",EMIT if lamps else METAL)
        g.obj("box",(sign*.666,front+.008,.178),(.253,.044,.019),"d69255",METAL)
    front=-2.433*shape[1]
    g.obj("soft",(0,front,.242),(1.020,.062,.131),"202532",CARBON)
    for z in (.205,.228,.250,.274):
        g.obj("box",(0,front-.033,z),(.877,.019,.009),"364047",METAL)
    g.obj("cyl",(0,-2.17*shape[1],.438),(.046,.046,.009),"a82d45",CHROME,rotation(x=.18))
    Prop(s,g.p((0,2.464*shape[1],.513)),z=yaw+math.pi).type("JAGUAR",(0,0,0),.61,.070,"d5e2df")
    Prop(s,g.p((0,2.461*shape[1],.384)),z=yaw+math.pi).type("XJ220",(0,0,0),.47,.067,"a6ccbf")
