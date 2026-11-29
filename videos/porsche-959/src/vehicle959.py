"""Porsche 959, with a 2.27 m wheelbase and a moulded-through rear wing."""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator

from lighting import CARBON, METAL, PAINT, TINTED_GLASS, TIRE
from models import CHROME, EMIT
from studio import rotation
from vehicle import Group, patch, tessellate, tire_mesh

AXLES = (-1.22, 1.05)
TYRES = (.315, .327)
SILVER = "abbac8"
SECTIONS = np.array([
    (-2.13,.72,.39,.39), (-2.08,.83,.41,.43), (-1.92,.895,.44,.52),
    (-1.69,.918,.47,.644), (-1.24,.925,.50,.753), (-.88,.917,.55,.741),
    (-.56,.907,.588,.676), (-.20,.887,.615,.627), (.27,.903,.622,.641),
    (.66,.917,.615,.704), (1.02,.925,.603,.747), (1.40,.923,.592,.727),
    (1.73,.903,.566,.654), (2.01,.857,.519,.565), (2.13,.817,.510,.534),
])
SHELL = PchipInterpolator(SECTIONS[:,0], SECTIONS[:,1:], axis=0)
CABIN = PchipInterpolator(
    [-.67,-.49,-.20,.05,.32,.55,.81,1.11,1.40,1.58],
    [(.61,.62,.63),(.598,.645,.823),(.566,.649,1.079),(.533,.65,1.225),
     (.516,.649,1.257),(.489,.645,1.219),(.467,.639,1.106),
     (.441,.621,.927),(.420,.598,.750),(.402,.582,.605)], axis=0,
)


def hood(y, u, side):
    w, centre, outer = SHELL(y)
    return np.array((side*w*u, y, centre+(outer-centre)*u**3.6))


def flank(y, u, side):
    w, _, top = SHELL(y)
    bottom = .155
    for axle, rad in zip(AXLES, TYRES):
        delta = abs(y-axle)
        opening = rad+.040
        if delta < opening:
            bottom = max(bottom, rad-.037+math.sqrt(opening**2-delta**2))
    return np.array((side*w*(1-.091*u**2), y, top+u*(min(top-.004,bottom)-top)))


def canopy(y, u, side):
    w, base, peak = CABIN(y)
    return np.array((side*w*u, y, peak-(peak-base)*u**3.1))


def register(stage):
    rows = sorted({*np.linspace(-2.13,2.13,71), *SECTIONS[:,0],
                   *(ax+sign*(r+.04)+d for ax,r in zip(AXLES,TYRES)
                     for sign in (-1,1) for d in (-.002,0,.002))})
    for n,r in enumerate(TYRES):
        stage.mesh(f"959_tyre{n}", tire_mesh(r, .225+n*.056))
    for side in (-1,1):
        for name, fn, normal in (("hood",hood,(.25*side,0,1)),("flank",flank,(side,0,0))):
            stage.mesh(f"959_{name}{side}", tessellate(
                lambda y,u: fn(y,u,side),rows,np.linspace(0,1,11),normal))
        for name, lo, hi, u0, u1 in (
            ("screen",-.67,.014,0,1),("roof",.014,.65,0,.74),
            ("door_glass",.014,.65,.74,1),("rear_glass",.65,1.58,0,1),
        ):
            stage.mesh(f"959_{name}{side}", tessellate(
                lambda y,u: canopy(y,u,side),np.linspace(lo,hi,19),
                np.linspace(u0,u1,11),(side*.3,0,1)))
        # Flush teardrop headlamp lenses follow the raised 911-derived front wings.
        for name, scale, z in (("bezel",1,.014),("lens",.89,.022)):
            ring = [hood(-1.63+scale*.269*math.cos(a),
                         .792+scale*.169*math.sin(a),side)+(0,0,z)
                    for a in np.linspace(0,math.tau,25)[:-1]]
            stage.mesh(f"959_{name}{side}", patch([hood(-1.63,.792,side)+(0,0,z),*ring,ring[0]],(0,0,1)))
        # Intake scallop ahead of each rear arch.
        intake = [flank(y,u,side)+(side*.015,0,0)
                  for y,u in ((.46,.41),(.66,.26),(.74,.43),(.66,.69),(.49,.7),(.43,.59))]
        stage.mesh(f"959_duct{side}",patch(intake,(side,0,0)))


def car(stage, origin=(0,0,0), yaw=0, *, spin=0., lamps=False):
    g = Group(stage,origin,yaw)
    g.obj("soft",(0,-2.073,.304),(1.638,.150,.262),SILVER,PAINT)
    g.obj("soft",(0,2.074,.351),(1.663,.121,.365),SILVER,PAINT)
    g.obj("box",(0,-2.152,.257),(.865,.034,.130),"161e2b",CARBON)
    for z in (.222,.252,.282):
        g.obj("box",(0,-2.174,z),(.826,.017,.012),"4e6573",METAL)
    g.obj("soft",(0,-.08,.182),(1.57,3.88,.13),"191f29",CARBON)
    g.obj("box",(0,2.141,.461),(1.61,.029,.128),"252637",CARBON)
    g.obj("box",(0,2.161,.473),(1.52,.019,.045),"b62833",METAL)
    g.obj("soft",(0,1.89,.812),(1.55,.40,.107),SILVER,PAINT,rotation(x=-.12))
    g.obj("soft",(0,1.93,.758),(1.37,.24,.026),"25333d",CARBON)
    g.obj("box",(0,-1.91,.452),(.048,.065,.011),"c7a254",CHROME)
    for side in (-1,1):
        for name, col, mat in (
            ("hood",SILVER,PAINT),("flank",SILVER,PAINT),("roof",SILVER,PAINT),
            ("screen","112734",TINTED_GLASS),("door_glass","10222e",TINTED_GLASS),
            ("rear_glass","132b37",TINTED_GLASS),("bezel","263341",CARBON),
            ("lens","b0c8ca",EMIT if lamps else CHROME),("duct","19232d",CARBON),
        ):
            g.obj(f"959_{name}{side}",(0,0,0),(1,1,1),col,mat)
        for a,b,width in (((side*.87,1.32,.716),(side*.765,1.79,.814),.087),
                           ((side*.765,1.79,.814),(side*.70,2.05,.595),.084)):
            g.bar(a,b,width,SILVER,PAINT)
        g.obj("soft",(side*.715,1.89,.712),(.177,.415,.246),SILVER,PAINT,rotation(x=-.26))
        g.obj("box",(side*.666,-2.143,.328),(.235,.029,.056),"eabb7e",EMIT if lamps else METAL)
        g.obj("box",(side*.625,2.161,.494),(.339,.024,.074),"e34243",METAL)
        g.obj("box",(side*.759,2.168,.457),(.103,.026,.035),"e28d39",METAL)
        g.obj("cyl",(side*.57,2.115,.213),(.049,.049,.181),"8e9ba7",CHROME,rotation(x=math.pi/2))
        g.obj("soft",(side*.681,-.305,.805),(.184,.238,.112),SILVER,PAINT)
        g.bar((side*.59,-.28,.752),(side*.689,-.296,.794),.025,SILVER,PAINT)
        for n,(y,r) in enumerate(zip(AXLES,TYRES)):
            hub = side*(.785-n*.012)
            g.obj(f"959_tyre{n}",(hub,y,r),(1,1,1),"211f29",TIRE)
            face = hub+side*(.109+n*.027)
            wheel = rotation(y=math.pi/2)
            g.obj("cyl",(face,y,r),(r*.801,r*.801,.034),"c3c6c9",CHROME,wheel)
            g.obj("cyl",(face+side*.022,y,r),(r*.731,r*.731,.022),"353c48",METAL,wheel)
            g.obj("cyl",(face+side*.038,y,r),(r*.349,r*.349,.025),"b8bec6",CHROME,wheel)
            for n in range(5):
                a=n*math.tau/5+spin
                g.obj("soft",(face+side*.044,y+r*.50*math.cos(a),r+r*.50*math.sin(a)),
                      (.027,.135,.062),"c1c7cd",CHROME,rotation(x=a))
            g.obj("cyl",(face+side*.055,y,r),(.034,.034,.017),"89775c",METAL,wheel)
