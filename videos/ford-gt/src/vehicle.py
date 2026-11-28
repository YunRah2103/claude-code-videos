"""Hand-built second-generation Ford GT. Dimensions in metres, nose pointing -Y."""

import math

import numpy as np
from scipy.interpolate import PchipInterpolator

from lighting import CARBON, METAL, PAINT, TINTED_GLASS, TIRE
from models import CHROME, EMIT, MATT
from studio import quad, rotation, triangle, unit

BLUE="145cc5"
DARK="101624"
AXLES=(-1.37,1.34)
RADII=(.350,.375)
OUTER=(1.006,1.020)
STATIONS=np.array((
    (-2.375,.754,.396,.386),(-2.323,.887,.446,.432),(-2.216,.974,.491,.503),
    (-2.047,1.012,.552,.607),(-1.770,1.034,.594,.696),(-1.420,1.037,.632,.748),
    (-1.078,1.015,.652,.711),(-.736,.948,.652,.632),(-.385,.875,.636,.586),
    (.015,.821,.614,.562),(.333,.834,.598,.588),(.609,.920,.593,.638),
    (.903,.997,.603,.710),(1.294,1.043,.640,.767),(1.645,1.036,.636,.736),
    (1.933,1.005,.613,.677),(2.197,.966,.586,.609),(2.364,.893,.551,.550),
))
limits=(STATIONS[0,0],STATIONS[-1,0])
shell=PchipInterpolator(STATIONS[:,0],STATIONS[:,1:],axis=0)
pchip=lambda rows: PchipInterpolator(np.array(rows)[:,0],np.array(rows)[:,1:],axis=0)


def top(y,u,side):
    width,hood,outer=shell(y)
    f=u*u*(3-2*u)
    valley=.049*math.exp(-((y-.89)/.60)**2)*math.exp(-((u-.63)/.16)**2)
    channel=.039*math.exp(-((y+1.60)/.63)**2)*math.exp(-((u-.52)/.17)**2)
    return np.array((side*width*u,y,hood+(outer-hood)*f-valley-channel))


def arch(y):
    low=.111+.023*math.exp(-((y-.08)/1.05)**2)
    for cy,r in zip(AXLES,RADII):
        d=abs(y-cy)
        r+=.034
        if d<r:
            low=max(low,r-.025+math.sqrt(max(0.,r*r-d*d)))
    return low


def side_point(y,v,side):
    width,hood,outer=shell(y)
    low=min(outer-.004,arch(y))
    top_width=width*(1.-.049*v**1.8+.012*math.sin(math.pi*v))
    return np.array((side*top_width,y,outer+(low-outer)*v))


def tessellate(fn, us, vs, desired):
    vertices=[]
    for u0,u1 in zip(us,us[1:]):
        for v0,v1 in zip(vs,vs[1:]):
            coords=((u0,v0),(u1,v0),(u1,v1),(u0,v1))
            pts=[fn(u,v) for u,v in coords]
            face=np.cross(pts[1]-pts[0],pts[3]-pts[0])
            if np.linalg.norm(face)<1e-9:
                continue
            normals=[]
            for u,v in coords:
                a,b=max(us[0],u-.0006),min(us[-1],u+.0006)
                c,d=max(vs[0],v-.0006),min(vs[-1],v+.0006)
                n=np.cross(fn(b,v)-fn(a,v),fn(u,d)-fn(u,c))
                if np.linalg.norm(n) < 1e-9:
                    n=face
                normals.append(unit(n if np.dot(n,desired)>0 else -n))
            if np.dot(face,desired)<0:
                pts.reverse()
                normals.reverse()
            quad(pts,vertices,normals)
    return vertices


def patch(coords, direction):
    # Polygon strips use a triangle fan. All coordinates follow the shell curvature.
    vertices=[]
    a=np.asarray(coords[0])
    for i in range(1,len(coords)-1):
        b,c=np.asarray(coords[i]),np.asarray(coords[i+1])
        n=np.cross(b-a,c-a)
        if np.linalg.norm(n)>1e-9:
            triangle((a,b,c) if np.dot(n,direction)>0 else (a,c,b),vertices)
    return vertices


glass_sections=pchip((
    (-.99,.613,.639,.674),(-.80,.585,.635,.781),(-.56,.554,.624,.937),
    (-.29,.515,.607,1.052),(-.001,.482,.578,1.102),(.32,.437,.522,1.106),
    (.59,.371,.466,1.029),(.88,.322,.407,.919),(1.13,.305,.364,.783),(1.42,.342,.363,.652),
))


def canopy(y,u,side):
    w,base,peak=glass_sections(y)
    return np.array((side*w*u,y,peak-(peak-base)*u**2.45))


def tube_y(outer, inner, centre, thickness=.015, segments=44):
    x,y,z=centre
    data=[]
    for i in range(segments):
        a,b=math.tau*i/segments,math.tau*(i+1)/segments
        def p(r,t,k):
            return (x+r*math.cos(t),y+k,z+r*math.sin(t))
        quad((p(inner,b,0),p(outer,b,0),p(outer,a,0),p(inner,a,0)),data)
        quad((p(outer,a,-thickness),p(outer,b,-thickness),p(outer,b,0),p(outer,a,0)),data)
    return data


def tire_mesh(radius,thickness):
    vertices=[]
    stages=((-thickness*.51,radius*.69),(-thickness*.50,radius*.91),
            (-thickness*.39,radius*.99),(-thickness*.29,radius),
            (thickness*.30,radius),(thickness*.40,radius*.992),
            (thickness*.49,radius*.92),(thickness*.50,radius*.69))
    for i in range(56):
        a,b=(math.tau*j/56 for j in (i,i+1))
        for (x,r),(xx,rr) in zip(stages,stages[1:]):
            def p(d,rad,t):
                return np.array((d,rad*math.cos(t),rad*math.sin(t)))
            pts=(p(x,r,a),p(x,r,b),p(xx,rr,b),p(xx,rr,a))
            n0,n1=unit((rr-r,(x-xx)*math.cos(a),(x-xx)*math.sin(a))),unit((rr-r,(x-xx)*math.cos(b),(x-xx)*math.sin(b)))
            quad(pts,vertices,(-n0,-n1,-n1,-n0))
    return vertices


def wheel_face(radius, side):
    data=[]
    for i in range(5):
        for direction in (-1,1):
            theta=math.tau*i/5+direction*.065
            def blade(r,edge):
                angle=theta+direction*(r/radius-.32)*.29+edge*(.090-.040*r/radius)
                return (side*(.024+.029*(1-r/radius)),r*math.cos(angle),r*math.sin(angle))
            for j in range(4):
                a=radius*(.20+j*.19)
                b=radius*(.20+(j+1)*.19)
                p,q,r,s=blade(a,-1),blade(a,1),blade(b,1),blade(b,-1)
                quad((p,q,r,s) if side>0 else (p,s,r,q),data,[(side,0,0)]*4)
    return data


def register(s):
    ys=sorted({*np.linspace(*limits,70),*STATIONS[:,0],
               *(cy+sign*(r+.034)+d for cy,r in zip(AXLES,RADII)
                 for sign in (-1,1) for d in (-.003,-.001,0,.001,.003))})
    for side in (-1,1):
        # Snap panel widths to the same outside points on both surfaces.
        s.mesh(f"skin{side}",tessellate(lambda y,u:top(y,u,side),ys,np.linspace(0,1,16),(side*.22,0,1)))
        s.mesh(f"flank{side}",tessellate(lambda y,v:side_point(y,v,side),ys,np.linspace(0,1,8),(side,0,0)))
        for axle,radius,cy in zip(range(2),RADII,AXLES):
            s.mesh(f"spokes{side}{axle}",wheel_face(radius*.82,side))
            rows=np.linspace(-.04,math.pi+.04,53)
            skirt=[]
            for a,b in zip(rows,rows[1:]):
                def edge(t,offset):
                    y=cy+(radius+.033)*math.cos(t)
                    z=max(.109,arch(y))
                    return (side*(shell(y)[0]*.956-offset*.082),y,z+offset*.006)
                quad((edge(a,0),edge(b,0),edge(b,1),edge(a,1)),skirt)
            s.mesh(f"liner{side}{axle}",skirt)
        for tag,lo,hi in (("windscreen",-.99,-.24),("roof",-.24,.53),("backlight",.53,1.42)):
            if tag=="roof":
                fn=lambda y,u: canopy(y,u*.73,side)
            else:
                fn=lambda y,u: canopy(y,u,side)
            s.mesh(f"{tag}{side}",tessellate(fn,np.linspace(lo,hi,21),np.linspace(0,1,14),(side*.15,0,1)))
        side_window=tessellate(lambda y,v:canopy(y,.73+.27*v,side),np.linspace(-.24,.53,22),np.linspace(0,1,8),(side,0,1))
        s.mesh(f"sideglass{side}",side_window)
        rail=pchip(((.13,.410,1.070,.064),(.36,.492,1.048,.077),(.68,.615,.985,.096),(.99,.751,.879,.107),
                    (1.34,.864,.766,.104),(1.62,.929,.735,.084),(1.82,.930,.704,.035)))
        def bridge(y,v):
            x,z,w=rail(y)
            return np.array((side*(x+(v-.5)*w*2),y,z-.072*v**1.55+.017*math.sin(math.pi*v)))
        def underside(y,v):
            x,dy,z=bridge(y,v)
            return np.array((x,dy,z-.036-.019*math.sin(math.pi*v)))
        b_ys=np.linspace(.13,1.82,34)
        pieces=tessellate(bridge,b_ys,np.linspace(0,1,7),(side*.33,0,1))
        pieces.extend(tessellate(underside,b_ys,np.linspace(0,1,7),(side*.08,0,-1)))
        for a,b in zip(b_ys,b_ys[1:]):
            for v in (0,1):
                pts=(bridge(a,v),bridge(b,v),underside(b,v),underside(a,v))
                quad(pts if side*(1-2*v)>0 else tuple(reversed(pts)),pieces)
        s.mesh(f"bridge{side}",pieces)
        lens=[(-2.275,.76),(-2.226,.69),(-2.130,.69),(-1.943,.76),(-1.799,.872),
              (-1.818,.960),(-1.960,.950),(-2.170,.888)]
        def lens_pt(y,u,up):
            return top(y,u,side)+(0,0,up)
        s.mesh(f"lens{side}",patch([lens_pt(y,u,.016) for y,u in lens],(0,-.3,1)))
        s.mesh(f"lamp_border{side}",patch([lens_pt(y,u,.010) for y,u in
            ((-2.295,.756),(-2.23,.668),(-2.11,.666),(-1.927,.751),(-1.777,.855),
             (-1.792,.978),(-1.980,.965),(-2.190,.90))],(0,-.3,1)))
        s.mesh(f"duct{side}",patch(((side*.599,.365,.346),(side*.724,.385,.269),
               (side*.944,.873,.352),(side*.918,.835,.627),(side*.674,.485,.566)),(side,0,.4)))
    for n,r in enumerate(RADII):
        s.mesh(f"tire{n}",tire_mesh(r,.243 if n==0 else .278))
        for side in (-1,1):
            s.mesh(f"rim{side}{n}",tube_y(r*.825,r*.774,(0,0,0),.021))
    nose=[]
    for a,b in zip(np.linspace(-1,1,23),np.linspace(-1,1,23)[1:]):
        def p(u,v):
            w=shell(limits[0])[0]+.044*v
            x=w*u
            return (x,-2.374+.045*v+.026*abs(u)**3,.395-.28*v-.015*abs(u))
        for c,d in zip(np.linspace(0,1,7),np.linspace(0,1,7)[1:]):
            quad((p(a,d),p(b,d),p(b,c),p(a,c)),nose)
    s.mesh("nose_skin",nose)
    for side in (-1,1):
        s.mesh(f"air_curtain{side}",patch(((side*.551,-2.363,.155),(side*.731,-2.347,.373),
            (side*.782,-2.331,.396),(side*.757,-2.317,.182),(side*.704,-2.331,.135)),(0,-1,0)))
    s.mesh("intake",patch(((-.738,-2.342,.120),(-.551,-2.373,.271),(-.411,-2.386,.302),
                           (.411,-2.386,.302),(.551,-2.373,.271),(.738,-2.342,.120)),(0,-1,0)))
    s.mesh("tail_skin",patch(((-.90,2.364,.548),(-.89,2.393,.253),(-.75,2.372,.133),
                            (.75,2.372,.133),(.89,2.393,.253),(.90,2.364,.548)),(0,1,0)))
    for i,(r,w) in enumerate(((.150,.028),(.123,.010),(.092,.012),(.111,.018))):
        s.mesh(f"rear_ring{i}",tube_y(r,r-w,(0,0,0),.029))
    grill=[]
    for row in range(4):
        for col in range(-10,11):
            x=(col+.5*(row%2))*.053
            z=.142+row*.035
            if abs(x) > .65-row*.057:
                continue
            y=-2.391+.031*(x/.75)**2
            for j in range(6):
                a,b=math.tau*j/6,math.tau*(j+1)/6
                o=.024
                p=(x+o*math.cos(a),y,z+o*.77*math.sin(a))
                q=(x+o*math.cos(b),y,z+o*.77*math.sin(b))
                quad((p,q,(q[0]*.997,y,q[2]-.003),(p[0]*.997,y,p[2]-.003)),grill,[(0,-1,0)]*4)
    s.mesh("grille",grill)
    s.mesh("splitter",patch(((-.88,-2.285,.100),(-.794,-2.411,.102),(-.68,-2.435,.105),
                            (.68,-2.435,.105),(.794,-2.411,.102),(.88,-2.285,.1),
                            (.86,-2.18,.1),(-.86,-2.18,.1)),(0,0,1)))


class Group:
    def __init__(self,s,origin,yaw=0):
        self.s=s
        self.o=np.asarray(origin)
        self.r=rotation(z=yaw)
    def p(self,p):
        return self.o+self.r@p
    def obj(self,mesh,p,sizes,color,finish=MATT,rot=None):
        self.s.obj(mesh,self.p(p),sizes,color,finish,self.r if rot is None else self.r@rot)
    def bar(self,a,b,r,color,finish=MATT,model="rod"):
        self.s.bar(self.p(a),self.p(b),r,color,finish,model)
    def line(self,points,r,color,finish=MATT):
        self.s.line([self.p(p) for p in points],r,color,finish)


def gt(s, origin=(0,0,0), yaw=0, spin=0., wing=0., lamps=True):
    g=Group(s,origin,yaw)
    for side in (-1,1):
        g.obj(f"air_curtain{side}",(0,0,0),(1,1,1),"142433",CARBON)
        for name in ("skin","flank","bridge","roof"):
            g.obj(f"{name}{side}",(0,0,0),(1,1,1),BLUE,PAINT)
        for name in ("windscreen","sideglass","backlight"):
            g.obj(f"{name}{side}",(0,0,0),(1,1,1),"162b46",TINTED_GLASS)
        for name,col in (("lamp_border","171b28"),("lens","536b87"),("duct","111725")):
            g.obj(f"{name}{side}",(0,0,0),(1,1,1),col,TINTED_GLASS if name!="duct" else CARBON)
        g.line([top(y,u,side)+(0,0,.021) for y,u in [(-2.235,.754),(-2.188,.722),(-2.085,.729),
                       (-1.976,.772),(-1.845,.856),(-1.851,.920)]],.010,"e7f8ff",EMIT if lamps else CHROME)
        for i,(y,u) in enumerate(((-2.153,.761),(-2.059,.806),(-1.984,.841))):
            p=top(y,u,side)+(0,-.003,.023)
            g.obj("soft",p,(.086,.041,.014),"d1effb",EMIT if lamps else CHROME,
                  rotation(x=.43,z=side*-.39))
        g.line([canopy(y,.97,side)+(0,0,.012) for y in np.linspace(-.99,-.24,9)],.013,"163050",METAL)
        g.line([canopy(y,.73,side)+(0,0,.010) for y in np.linspace(-.24,.53,11)],.009,"26658f",METAL)
        g.line([canopy(y,.985,side)+(0,0,.008) for y in np.linspace(-.98,.30,11)],.008,"122944",CARBON)
        for i in range(7):
            y=-1.74+i*.08
            a=top(y,.34,side)+(0,0,.010)
            b=top(y+.056,.56,side)+(0,0,.009)
            g.bar(a,b,.011,"102236",CARBON)
        for i in range(6):
            p=.08*i
            g.bar((side*(.66+p*.27),.438+p*.66,.328-p*.055),
                  (side*(.688+p*.38),.456+p*.79,.552+p*.04),.013,"242f43",CARBON)
        g.line([(side*.987,-.97,.13),(side*.855,-.63,.126),(side*.785,.03,.112),
                (side*.885,.67,.127),(side*.959,.935,.147)],.032,"171c25",CARBON)
        g.line([(side*.911,-.86,.598),(side*.848,-.507,.459),(side*.842,-.414,.247),
                (side*.781,.26,.205),(side*.866,.592,.322)],.0048,"183953",CARBON)
        g.bar((side*.610,-.705,.701),(side*.763,-.672,.735),.027,"102335",CARBON)
        g.obj("soft",(side*.788,-.670,.757),(.153,.175,.066),BLUE,PAINT,rotation(z=side*.21))
        g.obj("soft",(side*.798,-.572,.751),(.085,.021,.043),"96b3c9",CHROME)
        g.obj("soft",(side*.773,.204,.571),(.105,.042,.017),"1c5591",METAL,rotation(z=side*.09))
        for axle,(y,r,x) in enumerate(zip(AXLES,RADII,OUTER)):
            width=.243 if axle==0 else .278
            x=side*x
            g.obj(f"liner{side}{axle}",(0,0,0),(1,1,1),"0c1220",CARBON)
            g.obj(f"tire{axle}",(x-side*width*.47,y,r),(1,1,1),"1c202a",TIRE)
            turn=rotation(x=spin/r)
            g.obj("cyl",(x-side*.037,y,r),(r*.70,r*.70,.028),"848793",METAL,rotation(y=math.pi/2))
            g.obj("cyl",(x-side*.069,y,r),(r*.792,r*.792,.028),"242c3b",CARBON,rotation(y=math.pi/2))
            g.obj("soft",(x-side*.019,y-.169,r+.064),(.032,.102,.133),"f7b454",METAL,rotation(x=-.31))
            g.obj(f"spokes{side}{axle}",(x-side*.017,y,r),(1,1,1),"c5ccd7",CHROME,turn)
            g.obj(f"rim{side}{axle}",(x+side*.007,y,r),(1,1,1),"c9d4e6",METAL,rotation(z=-side*math.pi/2))
            g.obj("cyl",(x+side*.025,y,r),(.064,.064,.023),"aebbd2",CHROME,rotation(y=math.pi/2))
            g.obj("cyl",(x+side*.038,y,r),(.037,.037,.009),"232832",METAL,rotation(y=math.pi/2))
            for i in range(18):
                a=i*math.tau/18+spin/r
                g.obj("cyl",(x-side*.022,y+.214*math.cos(a),r+.214*math.sin(a)),(.007,.007,.009),"262b36",CARBON,rotation(y=math.pi/2))
        g.obj("soft",(side*.689,2.329,.418),(.387,.121,.280),"131923",CARBON)
        g.obj("rear_ring0",(side*.712,2.418,.430),(1,1,1),"bd1732",EMIT if lamps else CHROME)
        g.obj("rear_ring1",(side*.712,2.423,.430),(1,1,1),"ff5861",EMIT if lamps else CHROME)
        g.obj("cyl",(side*.712,2.408,.430),(.116,.116,.022),"171c26",CARBON,rotation(x=math.pi/2))
        g.obj("rear_ring3",(side*.132,2.414,.412),(1,1,1),"77818d",CHROME)
        g.obj("rear_ring2",(side*.132,2.426,.412),(1,1,1),"172333",CARBON)
        g.obj("cyl",(side*.132,2.404,.412),(.078,.078,.026),"090e15",CARBON,rotation(x=math.pi/2))
        for i in range(5):
            g.obj("box",(side*(.14+.144*i),2.325,.152),(.024,.333,.145),"151d28",CARBON,rotation(x=.15))
        g.obj("box",(side*.556,2.407,.247),(.352,.021,.018),"b6202a",EMIT if lamps else METAL)
        for i in range(6):
            a=.54+i*.13
            g.bar((side*.35,a,.958-.29*(a-.49)),(side*.429,a+.01,.930-.29*(a-.49)),.009,"172132",CARBON)
    for name,col,finish in (("nose_skin",BLUE,PAINT),("tail_skin",BLUE,PAINT),("intake","111521",CARBON),
                            ("grille","4a5361",METAL),("splitter","171e29",CARBON)):
        g.obj(name,(0,0,0),(1,1,1),col,finish)
    g.obj("soft",(0,2.180,.114),(1.671,.480,.053),"151d28",CARBON)
    g.obj("soft",(0,2.391,.269),(.288,.024,.102),"182131",CARBON)
    g.obj("soft",(0,-.030,.125),(1.506,2.25,.064),"172131",CARBON)
    g.obj("soft",(0,-2.292,.458),(.135,.088,.013),"b6cbe0",CHROME,rotation(x=.31))
    g.obj("soft",(0,-2.296,.467),(.109,.065,.010),"164b9c",PAINT,rotation(x=.31))
    for i in range(4):
        x=-.033+i*.016
        g.bar((x,-2.314,.478),(x+.010,-2.287,.486),.0033,"d3e9fa",CHROME)
    for side in (-1,1):
        g.bar((side*.56,2.06,.58),(side*.56,2.16,.619+wing),.024,"1c2733",CARBON)
    g.obj("box",(0,2.178,.615+wing),(1.814,.235,.047),BLUE,PAINT,rotation(x=-.047+wing*.36))
    g.obj("box",(0,2.282,.614+wing),(1.823,.027,.024),"192637",CARBON)
