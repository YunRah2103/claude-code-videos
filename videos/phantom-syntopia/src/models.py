"""Original low-poly models based on the repository cast and press references."""

import math
import random

import numpy as np

from studio import ease, lerp, quad, rgb, rotation, triangle

MATT = (0.,.65,0.,0.)
GRAIN = (0.,.72,1.,0.)
CLOTH = (0.,.70,2.,0.)
CHROME = (.94,.16,0.,0.)
NICKEL = (.68,.27,0.,0.)
PAINT = (.71,.20,3.,0.)
GLASS = (.65,.18,0.,.1)
ORGANZA = (.48,.33,4.,.12)
EMIT = (.08,.34,0.,1.25)
DARK = "181724"
WHITE = "f7f7fa"
SKIN = "c08862"
HAIR = "231a1c"
GLASSES = "a9b0bb"
PANTS = "2b2d33"
JADE = "384d51"
MIDNIGHT = "272c47"
PURPLE = "352f4b"
GOLD = "ceab72"
SILVER = "a8a6b7"


def person(s, origin, t, *, scale=1., yaw=0., pitch=0., pose="idle",
           expression="curious", seated=False, smith=False, helmet=False,
           reach_targets=None, glance=(0.,0.), lean=0., wrestler=False):
    o = np.asarray(origin)
    tilt = rotation(z=yaw)
    head = rotation(pitch,y=lean+.025*math.sin(2*t))
    breath = .012*math.sin(t*3)
    skin = "c99875" if wrestler else "e5bfa1" if smith else SKIN
    hair = "674c40" if wrestler else "ab7546" if smith else HAIR
    jacket = "205b6f" if wrestler else "627c76" if smith else "2c3e66"
    lapel = "296b81" if wrestler else "48645f" if smith else "3b4d7a"
    face_base = np.array((0.,-.028,1.66+breath))
    def pt(p):
        return o + tilt @ (np.asarray(p)*scale)
    def obj(mesh,p,sizes,color,finish=MATT,rot=None):
        s.obj(mesh, pt(p), np.asarray(sizes)*scale, color, finish,
              tilt if rot is None else tilt@rot)
    def arm(a,b,r,color,model="rod"):
        s.bar(pt(a),pt(b),r*scale,color,MATT,model)
    def face(mesh,p,sizes,color,finish=MATT,rot=None):
        s.obj(mesh,pt(face_base + head@p),np.asarray(sizes)*scale,color,
              finish,tilt@head if rot is None else tilt@head@rot)
    def facebar(a,b,r,color,finish=MATT):
        s.bar(pt(face_base+head@a),pt(face_base+head@b),r*scale,color,finish)

    for sign in (-1,1):
        x = sign*.135
        hip = (x, .025,.77)
        knee = (x+sign*.028,-.44,.68) if seated else (x+sign*.012,-.018,.41)
        foot = (x+sign*.034,-.49,.12) if seated else (x+sign*.018,-.040,.095)
        arm(hip,knee,.105,PANTS,"cyl")
        arm(knee,foot,.092,PANTS,"cyl")
        obj("soft",(foot[0],foot[1]-.065,.085),(.21,.36,.15),WHITE)
        obj("soft",(foot[0],foot[1]-.074,.031),(.219,.366,.054),"9c9ea7")
    obj("soft",(0,.012,1.035+breath),(.512,.305,.588),jacket,CLOTH)
    obj("soft",(0,-.137,1.195+breath),(.223,.034,.261),WHITE)
    for i in (-1,1):
        obj("box",(i*.134,-.154,1.18+breath),(.100,.037,.292),lapel,CLOTH,rotation(y=i*.29))
    if smith:
        obj("box",(.148,-.159,1.167+breath),(.084,.021,.042),GOLD,NICKEL)
    else:
        obj("orb",(0,-.155,.982+breath),(.017,.012,.017),"161929")
    obj("cyl",(0,.015,1.365+breath),(.097,.080,.18),skin)

    a = math.sin(3*t)
    poses = {
        "idle": ((-.29,-.07,.83),(.28,-.06,.83)),
        "point": ((-.31,-.12,.91),(.33,-.25,1.70)),
        "form": ((-.23,-.50,1.02),(.24,-.56,.995)),
        "recoil": ((-.50,-.19,1.17),(.46,-.13,1.29)),
        "telescope": ((-.10,-.47,1.49),(.17,-.41,1.48)),
        "seated": ((-.23,-.36,.75),(.24,-.38,.77)),
        "shrug": ((-.59,-.19,1.21),(.58,-.19,1.26)),
    }
    if reach_targets is not None:
        reach=reach_targets
    elif isinstance(pose,tuple):
        a_pose,b_pose,amount=pose
        reach=[lerp(a,b,amount) for a,b in zip(poses[a_pose],poses[b_pose])]
    else:
        reach=poses[pose]
    for side, p in zip((-1,1),reach):
        shoulder = (side*.243,.013,1.231+breath)
        p = np.array(p)+np.array((0.,.016*a,.023*a))
        bend = (np.array(shoulder)+p)*.5+np.array((side*.065,.058,-.093))
        arm(shoulder,bend,.073,jacket,"cyl")
        obj("orb",bend,(.072,.072,.072),jacket)
        arm(bend,p,.064,jacket,"cyl")
        direction = p-bend
        q = p+direction*.1
        obj("orb",q,(.064,.054,.069),skin)
        if pose == "point" and side == 1:
            arm(q,q+(.006,-.028,.108),.020,skin)

    face("facet",(0,.012,-.025),(.219,.171,.255),skin)
    for i in (-1,1):
        face("orb",(i*.208,.007,-.020),(.040,.049,.063),skin)
    face("facet",(0,.027,.122),(.229,.177,.168),hair)
    if not smith and not wrestler:
        for i in range(5):
            side = i-2
            face("facet",(side*.084,-.072,.231+(.026 if i in (1,2) else 0)),
                 (.082,.082,.108-i*.003),hair,rot=rotation(y=.54+side*.09))
        face("facet",(-.18,-.08,.093),(.061,.058,.090),hair,rot=rotation(y=-.24))
        face("facet",(.18,-.08,.093),(.061,.058,.087),hair,rot=rotation(y=.32))
    else:
        face("facet",(.036,-.085,.19),(.185,.109,.105),hair,rot=rotation(y=.19))
    blink = max(0.,1.-abs(((t+.29)%3.14)-1.43)*23)
    wide = 1.16 if expression == "shock" else 1.
    eye_height = .048 * wide * (1-.92*blink)
    for side in (-1,1):
        x = side*.087
        face("orb",(x,-.144,.025),(.047,.031,eye_height),WHITE)
        if blink < .7:
            face("orb",(x+.012*math.sin(t*2)+glance[0],-.171,.022+.32*abs(pitch)*.10+glance[1]),
                 (.022,.012,.022*wide),DARK)
            face("orb",(x+.007+glance[0],-.181,.033+.32*abs(pitch)*.10+glance[1]),
                 (.007,.005,.007),WHITE,EMIT)
        inner=.099+(expression=="shock")*.014-(expression=="annoyed")*.021
        outer=.101+(expression=="curious")*.021+(expression=="wry" and side>0)*.032
        facebar((x-side*.037,-.162,inner),(x+side*.041,-.156,outer),.012,hair)
        if not smith and not wrestler:
            corner = [(x-.064,-.187,-.032),(x+.064,-.187,-.032),
                      (x+.064,-.187,.082),(x-.064,-.187,.082)]
            for i in range(4):
                facebar(corner[i],corner[(i+1)%4],.009,GLASSES,NICKEL)
            facebar((side*.150,-.181,.047),(side*.209,-.026,.041),.009,GLASSES,NICKEL)
    if not smith and not wrestler:
        facebar((-.023,-.193,.042),(.023,-.193,.042),.009,GLASSES,NICKEL)
    face("facet",(0,-.176,-.036),(.037,.042,.052),skin)
    if expression == "shock":
        face("orb",(0,-.149,-.123),(.045,.023,.049+.025*math.sin(t*7)**2),"55222e")
    elif expression == "smile":
        for a,b in zip(((-.051,-.15,-.106),(-.021,-.167,-.129),(.030,-.165,-.124)),
                       ((-.021,-.167,-.129),(.030,-.165,-.124),(.060,-.151,-.104))):
            facebar(a,b,.009,"6d3a3b")
    elif expression == "annoyed":
        facebar((-.052,-.152,-.143),(0.,-.162,-.119),.010,"63343a")
        facebar((0.,-.162,-.119),(.047,-.151,-.145),.010,"63343a")
    elif expression == "wry":
        facebar((-.051,-.153,-.132),(.025,-.160,-.126),.009,"6d3a3b")
        facebar((.025,-.160,-.126),(.055,-.151,-.102),.009,"6d3a3b")
    elif expression == "deadpan":
        facebar((-.046,-.151,-.128),(.047,-.152,-.128),.009,"60333a")
    else:
        facebar((-.032,-.155,-.128),(.039,-.156,-.121),.009,"6d3a3b")
    if wrestler:
        face("orb",(0,.027,.214),(.234,.197,.111),"1e3d58",CLOTH)
        face("soft",(0,-.178,.191),(.371,.230,.033),"344f62",CLOTH,rot=rotation(x=.12))
        face("soft",(0,-.148,.254),(.071,.027,.045),"e1e2cd",CLOTH)
    if helmet:
        face("cyl",(0,.003,.217),(.265,.251,.045),"e6d7b6")
        face("orb",(0,.016,.240),(.229,.208,.096),"e6d7b6")
        face("box",(0,-.198,.225),(.047,.058,.042),"fff3c5",EMIT)


def roof_height(x,y):
    return 2.12 - .13*(abs(x)/1.15)**3 - .057*(y/1.74)**4


def roof_centre(lane,y):
    spine = .17*math.sin((y+.15)*1.86)+.09*math.sin((y+.49)*3.56)
    return lane*(.116+.041*math.cos(y*2.24))+.19*math.tanh((y+.22)*1.61)+spine


def roof_gap(lane,y):
    length = (1.49,1.54,1.64,1.68,1.70,1.64,1.54,1.40,1.27)[lane+4]
    window = max(0.,1-(abs(y+.035*(lane+1))/length)**3)
    return .016*window*(.85+.15*math.cos(y*5.1+lane*.6))


def panel_data():
    leather, silk = [], []
    ys = np.linspace(-1.75,1.75,75)
    for a,b in zip(ys,ys[1:]):
        def bands(y):
            result = [-1.13]
            for lane in range(-4,5):
                mid, gap = roof_centre(lane,y),roof_gap(lane,y)
                result.extend((mid-gap,mid+gap))
            return (*result,1.13)
        x1,x2 = bands(a),bands(b)
        for i in range(len(x1)-1):
            is_gap = i%2
            a0,a1,b0,b1=x1[i],x1[i+1],x2[i],x2[i+1]
            if abs(a0-a1)+abs(b0-b1) < .00001:
                continue
            def pos(x,y):
                return (x,y,roof_height(x,y)+(.016 if is_gap else 0.))
            def n(x,y):
                dx = -(roof_height(x+.003,y)-roof_height(x-.003,y))/.006
                dy = -(roof_height(x,y+.003)-roof_height(x,y-.003))/.006
                return (dx,dy,-1.)
            points=(pos(a0,a),pos(b0,b),pos(b1,b),pos(a1,a))
            normals=(n(a0,a),n(b0,b),n(b1,b),n(a1,a))
            quad(points,silk if is_gap else leather,normals)
    return leather,silk


def simple_roof_data():
    vertices = []
    xs,ys = np.linspace(-1.13,1.13,18),np.linspace(-1.75,1.75,23)
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(ys,ys[1:]):
            points=[(x,y,roof_height(x,y)) for x,y in ((a,c),(a,d),(b,d),(b,c))]
            quad(points,vertices)
    return vertices


def petal_data():
    out = []
    def edge(t,side):
        return (side*math.sin(math.pi*t)**.84*(.76+.24*t),
                t, -.17*math.sin(math.pi*t)*side-.63*t*t)
    for i in range(7):
        a,b=i/7,(i+1)/7
        for side in (-1,1):
            p,q=edge(a,side),edge(b,side)
            m,n=(0,a,-.52*a*a-.29*math.sin(math.pi*a)),(0,b,-.52*b*b-.29*math.sin(math.pi*b))
            if a == 0:
                triangle((m,n,q) if side==1 else (m,q,n),out)
            elif b == 1:
                triangle((m,n,p) if side==1 else (m,p,n),out)
            else:
                quad((m,n,q,p) if side==1 else (m,p,q,n),out)
    return out


def transform_mesh(vertices, centre, scale, rotate):
    data=np.array(vertices,dtype="f4")
    data[:,:3]=(data[:,:3]*scale)@rotate.T+centre
    data[:,3:]=(data[:,3:]/scale)@rotate.T
    return data


def roof_objects(s):
    leather,silk=panel_data()
    s.mesh("canopy", leather)
    s.mesh("weave", silk)
    s.mesh("plain_roof", simple_roof_data())
    petal=petal_data()
    s.mesh("petal",petal)
    rng=random.Random(17)
    groups=[[],[],[]]
    for i in range(162):
        lane=(i % 9)-4
        y= -1.51 + (i//9)/17*2.98 + rng.uniform(-.037,.037)
        x=roof_centre(lane,y)+rng.uniform(-.047,.047)
        height=roof_height(x,y)
        sizes=(rng.uniform(.012,.025),rng.uniform(.072,.132),rng.uniform(.077,.16))
        groups[i%3].append(transform_mesh(petal,(x,y,height-.013),sizes,
                                          rotation(y=rng.uniform(-.25,.25),z=-.43+.57*math.sin(y*4.1)+rng.uniform(-.27,.27))))
    for i,data in enumerate(groups):
        s.mesh(f"petals{i}",np.concatenate(data))
    points=[]
    for i in range(995):
        dynamic=i<187
        y=rng.uniform(-1.64,1.64)
        x=(roof_centre(rng.randrange(-4,5),y)+rng.choice((-1,1))*rng.uniform(.024,.074)
           if dynamic else rng.uniform(-1.105,1.105))
        size=rng.uniform(7.0,12.7) if i%23 else rng.uniform(17.,24.)
        points.append((x,y,roof_height(x,y)-.025, (1.64-y)/3.28,rng.uniform(0,20),size,float(dynamic)))
    s.syntopia=s.point_cloud(points)
    s.plain=s.point_cloud([(x,y,z,w,p,size*.90,0.) for x,y,z,w,p,size,d in points[357:]])
    s.macro_light=s.point_cloud([(0,-.212,1.023,0,3.,41.,1.),(.20,-.17,1.026,.15,10.,25.,1.),
                                  (-.218,-.13,1.026,.30,5.,28.,1.),(.32,.08,1.027,.48,12.,19.,1.),
                                  (-.22,.22,1.027,.68,17.,20.,1.),(.013,.22,1.027,.80,14.,19.,1.)])
    macro=[]
    for lane in range(-3,4):
        for i in range(25):
            y=-.61+i/24*1.17
            x=lane*.123+.055*math.sin(y*5.4+lane*.17)+rng.uniform(-.026,.026)
            macro.append((x,y,1.051+rng.uniform(0,.008), (y+.62)/1.18,
                          rng.uniform(0,20),rng.uniform(6,17),1.))
    s.swatch=s.point_cloud(macro)


def cabin(s, show_weave, wave=2., glint=0.):
    s.obj("canopy" if show_weave else "plain_roof",(0,0,0),(1,1,1),"5d526a",(.11,.60,1.,.05+glint))
    if show_weave:
        s.obj("weave",(0,0,0),(1,1,1),"96a0b7",(.72,.26,2.,.11+glint))
        for i,color in enumerate(("62596e","95869b","524859")):
            s.obj(f"petals{i}",(0,0,0),(1,1,1),color,(.55,.31,4.,.09+glint))
    s.stars(s.syntopia if show_weave else s.plain,wave)
    s.obj("box",(0,0,.05),(2.34,3.57,.20),"222331",CLOTH)
    for side in (-1,1):
        x=side*1.08
        for ya,yb in ((-1.72,-.13),(-.075,1.63)):
            for level in (1.035,1.964):
                s.bar((x,ya,level),(x,yb,level-.021),.062,"6c6178",CLOTH,"cyl")
            s.obj("box",(side*1.18,(ya+yb)/2,1.50),(.065,yb-ya,.92),"324764",(.45,.25,0.,.48))
            for k in range(4):
                y=ya+.13+k*.34
                s.bar((side*1.145,y,1.30),(side*1.143,y+.38,1.73),.007,"92adc8",(.4,.15,0.,.42))
            s.obj("box",(x,(ya+yb)/2,.64),(.162,yb-ya,.72),"9a899c",GRAIN)
            s.bar((x-side*.092,ya+.06,1.005),(x-side*.092,yb-.04,1.005),.012,"c7ac98",NICKEL)
            s.obj("soft",(x-side*.125,(ya+yb)/2,.739),(.16,yb-ya-.25,.124),"71627d",GRAIN)
            s.obj("soft",(x-side*.104,yb-.27,.906),(.05,.185,.07),"bcb0b6",CHROME)
        for y in (-1.65,-.09,1.60):
            s.bar((x,y,.91),(side*1.04,y+.04,1.992),.073,"a696a5",CLOTH,"cyl")
    for y in (1.72,-1.74):
        for sign in (-1,1):
            s.bar((sign*.02,y,2.05),(sign*1.08,y,1.93),.07,"8d7e94",GRAIN,"cyl")
    s.obj("soft",(0,1.73,.72),(2.20,.25,1.22),"70677d",GRAIN)
    for side in (-1,1):
        x=side*.57
        s.obj("soft",(x,1.12,.61),(.85,.80,.24),"776980",CLOTH)
        s.obj("soft",(x,1.45,.99),(.83,.255,.83),"756681",CLOTH,rotation(x=-.14))
        s.obj("soft",(x,1.50,1.51),(.38,.246,.27),"978598",GRAIN,rotation(x=-.14))
        for j in range(8):
            z=.73+j*.07
            s.bar((x-.34,1.30-(z-.73)*.05,z),(x+.34,1.30-(z-.73)*.05,z+.008),.006,"8e8193",CLOTH)
    s.obj("soft",(0,1.07,.78),(.26,.79,.194),"756682",GRAIN)
    s.obj("box",(0,1.01,.881),(.18,.26,.018),"342741",PAINT)
    # Low front seatbacks and glossy broad console frame the rear lounge.
    for side in (-1,1):
        s.obj("soft",(side*.61,-1.40,.58),(.75,.34,1.04),"71647c",GRAIN,rotation(x=-.23))
        s.obj("soft",(side*.61,-1.31,1.14),(.34,.27,.27),"a493a8",GRAIN)


def phantom(s):
    body="252233"
    s.obj("box",(0,.05,.57),(1.99,5.37,.56),body,PAINT)
    s.obj("soft",(0,-.08,.84),(2.03,5.53,.38),body,PAINT)
    s.obj("box",(0,-1.69,1.017),(1.84,1.77,.174),"2d233d",PAINT,rotation(x=.045))
    s.obj("soft",(0,-2.635,.53),(2.01,.39,.35),"292335",PAINT)
    s.obj("soft",(0,2.57,.72),(2.0,.56,.51),body,PAINT)
    s.obj("box",(0,1.96,1.015),(1.84,1.31,.140),body,PAINT)
    s.obj("roof_paint",(0,0,0),(1,1,1),body,PAINT)
    s.obj("greenhouse",(0,0,0),(1,1,1),"34425e",GLASS)
    for side in (-1,1):
        x=side*.981
        for y in (-1.78,1.77):
            s.obj("cyl",(x,y,.445),(.423,.423,.285),"181922",MATT,rotation(y=math.pi/2))
            s.obj("cyl",(x+side*.141,y,.445),(.321,.321,.071),"393b47",NICKEL,rotation(y=math.pi/2))
            s.obj("cyl",(x+side*.180,y,.445),(.274,.274,.014),"252a36",CHROME,rotation(y=math.pi/2))
            for i in range(13):
                angle=math.tau*i/13
                c,d=math.cos(angle),math.sin(angle)
                s.bar((x+side*.19,y+c*.098,.445+d*.098),(x+side*.19,y+c*.266,.445+d*.266),.015,"6f7081",CHROME)
            s.obj("cyl",(x+side*.203,y,.445),(.09,.09,.034),"b6bdc2",CHROME,rotation(y=math.pi/2))
        s.bar((side*1.002,-2.38,1.015),(side*1.003,2.48,1.012),.009,"bb9e8c",NICKEL)
        s.bar((side*.882,-.68,1.115),(side*.879,1.90,1.113),.013,"a3a6b0",CHROME)
        s.bar((side*.883,-1.003,1.096),(side*.735,-.589,1.59),.029,"625672",PAINT)
        s.bar((side*.875,2.050,1.089),(side*.734,1.557,1.58),.046,"625873",PAINT)
        for y in (.48,1.17):
            s.bar((side*.876,y,1.108),(side*.739,y-.07,1.586),.023,"2c2838",PAINT,"cyl")
        for y in (.47,.76):
            s.obj("soft",(side*1.019,y,.939),(.038,.165,.039),"a4a7ad",CHROME)
        s.obj("soft",(side*1.036,-.739,1.141),(.23,.226,.102),"3c334c",PAINT)
        s.obj("box",(side*.718,-2.721,.920),(.441,.065,.196),"161b2b",CHROME)
        s.obj("box",(side*.710,-2.761,.950),(.397,.031,.040),"bdcedd",EMIT)
        s.obj("box",(side*.708,-2.763,.862),(.344,.027,.027),"afc4d7",EMIT)
        for j in range(3):
            s.obj("orb",(side*(.60+j*.097),-2.772,.910),(.043,.013,.025),"344a65",GLASS)
        s.obj("soft",(side*.775,-2.785,.506),(.361,.048,.10),"161b25",NICKEL)
        s.obj("box",(side*.752,2.808,.879),(.235,.039,.141),"882b48",EMIT)
    s.obj("box",(0,-2.744,.835),(.947,.108,.571),"a0a8b8",CHROME)
    s.obj("box",(0,-2.801,.817),(.876,.029,.467),"1b1c2a",NICKEL)
    for j in range(-12,13):
        s.obj("box",(j*.034,-2.830,.822),(.013,.035,.456),"a9acb9",CHROME)
    s.obj("box",(0,-2.837,1.101),(.947,.035,.035),"d6d2d0",CHROME)
    s.obj("soft",(0,-2.62,1.127),(.100,.104,.034),"a7aab2",CHROME)
    s.bar((0,-2.62,1.142),(0,-2.65,1.250),.017,"d5d8de",CHROME)
    for side in (-1,1):
        s.bar((0,-2.649,1.224),(side*.068,-2.589,1.258),.012,"d5d8de",CHROME)
    s.obj("orb",(0,-2.666,1.261),(.019,.019,.023),"d5d8de",CHROME)
    # Interlocking R forms on the enamel grille badge.
    s.obj("box",(0,-2.865,1.065),(.115,.013,.087),"25212d",NICKEL)
    for x,z in ((-.018,1.066),(.012,1.055)):
        points=((x,-2.874,z-.023),(x,-2.874,z+.025),(x+.020,-2.874,z+.025),
                (x+.022,-2.874,z+.010),(x,-2.874,z+.005))
        s.line(points,.0029,"dce3eb",EMIT)
        s.bar(points[-1],(x+.025,-2.874,z-.025),.0029,"dce3eb",EMIT)


def phantom_meshes(s):
    # The outside of the Phantom's glasshouse tapers towards the roof.
    bottom = [(-.881,-1.002,1.099),(.881,-1.002,1.099),
              (.872,2.048,1.099),(-.872,2.048,1.099)]
    upper = [(-.734,-.591,1.59),(.734,-.591,1.59),
             (.734,1.554,1.58),(-.734,1.554,1.58)]
    glass, cap = [], []
    for i in range(4):
        j=(i+1)%4
        quad((bottom[i],bottom[j],upper[j],upper[i]),glass)
    s.mesh("greenhouse",glass)
    roof=[(-.667,-.525,1.638),(.667,-.525,1.638),
          (.674,1.506,1.625),(-.674,1.506,1.625)]
    quad(roof,cap)
    for i in range(4):
        j=(i+1)%4
        quad((upper[i],upper[j],roof[j],roof[i]),cap)
    s.mesh("roof_paint",cap)
