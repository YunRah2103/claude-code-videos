"""Original LP400 cockpit and 4-litre Weber-fed V12 geometry for the YUB master."""
import math

import bpy

from assets.materials.yub_cinematic import grain, surface
from assets.vehicles.road_car import box, ellipsoid, keep_transform, label, line, loft, panel, pipe, seat


def ring(cx, cy, cz, radius, count=96, rake=0.):
    return [(cx + radius * math.cos(i * math.tau / count),
             cy + rake * math.sin(i * math.tau / count),
             cz + radius * math.sin(i * math.tau / count))
            for i in range(count + 1)]


def gauge(name, x, z, radius, limit, legend, mat):
    y = -.480
    pipe(name + " satin bezel", (x,y-.014,z),(x,y,z), radius, mat["chrome"], vertices=48)
    pipe(name + " dial", (x,y,z),(x,y+.002,z), radius*.924, mat["dark"], vertices=48)
    for i in range(27):
        a = math.radians(220 - i*260/26)
        u, v = math.cos(a), math.sin(a)
        inner = radius * (.69 if i % 4 == 0 else .79)
        line(name + " index", [(x+u*inner,y+.003,z+v*inner),
                               (x+u*radius*.86,y+.003,z+v*radius*.86)], .00065, mat["white"])
    for i in range(6):
        a = math.radians(220 - i*260/5)
        label(name + " numeral", str(round(limit*i/5)), (x+radius*.59*math.cos(a),y+.004,
              z+radius*.58*math.sin(a)-radius*.085), (math.pi/2,0,math.pi),radius*.17, mat["white"])
    a = math.radians(167 if limit==10 else 203)
    line(name+" needle", [(x,y+.006,z),(x+radius*.72*math.cos(a),y+.006,z+radius*.72*math.sin(a))],
         radius*.026,mat["amber"])
    label(name+" legend", legend, (x,y+.005,z-radius*.44),(math.pi/2,0,math.pi),radius*.153,mat["white"])


def cabin_detail(mat, hinges):
    mat["leather"] = grain(surface("LP400 | tobacco hide", (.235,.093,.042),.48,
                                  **{"Sheen Weight":.13}),390,.24,.00036)
    mat["insert"] = grain(surface("LP400 | stitched tobacco inserts", (.32,.132,.058),.53,
                                  **{"Sheen Weight":.17}),470,.22,.00044)
    mat["carpet"] = grain(surface("LP400 | brown loop carpet", (.053,.024,.013),.72),
                          324,.40,.0019)
    # The early narrowbody cabin has two low buckets and a raised transmission tunnel.
    box("Driver and passenger footwell carpet", (0.,-.12,.234), (1.45,1.37,.095),mat["carpet"],.04)
    box("Padded cabin bulkhead", (0.,.505,.532),(1.39,.08,.62),mat["leather"],.06,(-.23,0,0))
    for side in (-1,1):
        seat(side*.395,.065,.445,mat,side>0)
        seatback=((side*.397,.194,.882),(side*.397,.239,.900))
        pipe("Headrest mounting stem", *seatback,.012,mat["chrome"])
        box("Separate head restraint",(side*.395,.228,.887),(.207,.098,.101),mat["leather"],.042,(-.18,0,0))
        box("Upholstered sill",(side*.747,-.274,.332),(.144,.99,.115),mat["leather"],.02)
        for dy in (-.15,.14):
            box("Sill fastener",(side*.744,dy,.391),(.05,.028,.018),mat["chrome"],.004)
        door=hinges["door_L" if side>0 else "door_R"]
        points=[(side*.742,-.925,.610),(side*.617,.230,.666),(side*.718,.237,.395),(side*.844,-.778,.397)]
        card=panel("Tobacco door card",points,mat["leather"],.025,.012)
        pull=box("Door pull recess",(side*.710,-.222,.597),(.057,.231,.067),mat["dark"],.012)
        handle=pipe("Brushed door pull",(side*.700,-.292,.602),(side*.697,-.152,.609),.008,mat["chrome"])
        bpy.context.view_layer.update()
        for obj in (card,pull,handle):
            keep_transform(obj,door)
        panel("Webbing shoulder harness",[(side*.590,.432,.774),(side*.550,.441,.771),
              (side*.409,.303,.544),(side*.447,.286,.553)], mat["dark"], .007,.002)

    loft("Padded flat 1970s dashboard", [
        [(-.685,y,z),(-.47,y-.015,z+.01),(0.,y-.03,z+.017),(.47,y-.015,z+.01),(.685,y,z)]
        for y,z in ((-.982,.618),(-.850,.674),(-.683,.712),(-.541,.686),(-.506,.639),(-.530,.594))
    ], mat["trim"], True)
    box("Angular driver instrument pod",(.403,-.590,.749),(.427,.185,.161),mat["dark"],.022)
    panel("Instrument recess",[(.191,-.489,.672),(.62,-.489,.672),(.60,-.489,.804),(.215,-.489,.804)],
          mat["dark"],.006,.011)
    for name,x,z,r,n,legend in (
        ("Speed",.321,.741,.046,300,"km/h"),("Tachometer",.466,.741,.046,10,"x1000"),
        ("Fuel",.233,.754,.021,4,"FUEL"),("Water",.235,.700,.021,120,"TEMP"),
        ("Oil",.562,.758,.024,10,"OIL"),("Charge",.566,.704,.020,16,"VOLT")):
        gauge(name,x,z,r,n,legend,mat)
    for i in range(5):
        box("Warning lamp",(.302+.039*i,-.476,.681),(.016,.010,.008),mat["red" if i in (1,3) else "dark"],.002)
    box("Passenger glovebox",(-.423,-.492,.642),(.355,.016,.088),mat["trim"],.017)
    box("Small glovebox lock",(-.422,-.479,.636),(.020,.014,.011),mat["chrome"],.005)
    for x in (-.623,-.160,.132,.620):
        pipe("Round cabin vent",(x,-.504,.624),(x,-.486,.624),.028,mat["dark"],vertices=32)
        for z in (.606,.615,.624,.633,.642):
            line("Round vent grille",[(x-.018,-.483,z),(x+.018,-.483,z)],.0015,mat["chrome"])

    x,y,z=.403,-.320,.684
    loop=ring(x,y,z,.156,rake=-.033)
    line("Black leather steering rim",loop,.0165,mat["trim"])
    for i in (2,46,72):
        pos=loop[i]
        a=math.atan2(pos[2]-z,pos[0]-x)
        dx,dz=math.cos(a),math.sin(a)
        panel("Brushed three-spoke steering arm",[(x+dx*l-dz*w,y-.008,z+dz*l+dx*w)
              for l,w in ((.041,-.016),(.143,-.010),(.143,.010),(.041,.016))],mat["alloy"],.007,.005)
        for distance in (.088,.116):
            px,pz=x+dx*distance,z+dz*distance
            pipe("Steering spoke perforation",(px,y-.003,pz),(px,y+.001,pz),.005,mat["dark"],vertices=16)
    pipe("Steering horn hub",(x,y-.014,z),(x,y+.027,z),.061,mat["trim"],vertices=64)
    pipe("Horn button inset",(x,y+.027,z),(x,y+.029,z),.027,mat["dark"],vertices=40)
    label("Horn button badge","L", (x,y+.030,z-.013),(math.pi/2,0,math.pi),.028,mat["chrome"])
    for pos in (.31,.40,.50):
        box("Machined pedal",(pos,-.832,.304),(.051,.029,.080),mat["alloy"],.006,(.22,0,0))
        for j in range(4):
            line("Pedal grip",[(pos-.017,-.815,.283+.011*j),(pos+.017,-.815,.283+.011*j)],.002,mat["trim"])
    box("Tobacco transmission tunnel",(0,-.230,.348),(.198,1.045,.218),mat["leather"],.045)
    box("Switch plate",(0,-.480,.463),(.152,.185,.018),mat["dark"],.009)
    for j in range(7):
        x=(j%3-1)*.042
        y=-.531+(j//3)*.043
        box("Console rocker switch",(x,y,.478),(.025,.026,.016),mat["trim"],.004)
        box("Console switch marking",(x,y-.006,.487),(.010,.004,.002),mat["white"],.001)
    box("Gated shifter plate",(0,-.213,.465),(.098,.104,.011),mat["chrome"],.005)
    for x in (-.029,0,.029):
        box("Five-speed gate slot",(x,-.211,.471),(.006,.080,.002),mat["dark"],.001)
    box("Gate cross slot",(0,-.211,.472),(.065,.006,.002),mat["dark"],.001)
    pipe("Shift lever",(0,-.21,.469),(.011,-.215,.574),.008,mat["chrome"])
    ellipsoid("Black shift knob",(.011,-.215,.582),(.024,.024,.023),mat["trim"])


def v12(mat):
    cast = grain(surface("LP400 | oxidised cast aluminium", (.32,.295,.261),.43,.80),
                 230,.24,.0008)
    zinc = surface("LP400 | plated steel fittings",(.50,.48,.42),.27,.88)
    wrinkle = grain(surface("LP400 | black crackle cam covers",(.028,.024,.019),.53,.36),
                    186,.35,.0010)
    spark = surface("LP400 | brown distributor caps",(.17,.062,.025),.37)
    brass = surface("LP400 | yellow chromate and brass",(.36,.235,.090),.35,.82)
    tube = surface("LP400 | warm formed exhaust steel",(.23,.173,.111),.40,.75)
    box("Steel engine compartment tray",(0,1.019,.340),(.90,1.08,.056),mat["trim"],.020)
    box("Insulated forward bulkhead",(0,.489,.542),(.91,.068,.408),mat["trim"],.016)
    box("Crankcase block",(0,1.008,.460),(.376,.716,.205),cast,.025)
    box("Cast ribbed final-drive casing",(0,1.514,.410),(.34,.304,.18),cast,.027)
    for y in (.49,.61,.79,.99,1.20,1.37,1.45,1.54):
        box("Sand-cast case strengthening rib",(0,y,.442),(.378,.027,.179),cast,.007)
    for side in (-1,1):
        x=side*.257
        box("DOHC cylinder head",(x,1.022,.573),(.207,.690,.127),cast,.018,(0,side*.25,0))
        box("Wrinkle-coated cam cover",(x,1.017,.660),(.185,.696,.101),wrinkle,.020,(0,side*.15,0))
        for dx in (-.047,-.024,0,.024,.047):
            line("Raised cam cover cooling rib",[(x+dx,.692,.712),(x+dx,1.339,.712)],.0034,cast)
        label("Raised cam cover script","Lamborghini",(x,1.026,.726),(0,0,0),.027,zinc)
        for i in range(7):
            y=.717+i*.096
            for dx in (-.068,.068):
                pipe("Cam cover hex nut",(x+dx,y,.701),(x+dx,y,.721),.0079,zinc,vertices=6)
        for i in range(3):
            y=.791+i*.204
            x2=side*.143
            box("Weber sidedraft cast body",(x2,y,.672),(.128,.128,.103),cast,.016)
            box("Weber float lid",(x2,y,.727),(.097,.102,.018),zinc,.009)
            for dx in (-.037,.037):
                for dy in (-.039,.039):
                    pipe("Weber fillister lid screw",(x2+dx,y+dy,.735),(x2+dx,y+dy,.741),
                         .0056,zinc,vertices=8)
            for dy in (-.033,.033):
                y2=y+dy
                pipe("Sidedraft intake bell",(side*.100,y2,.680),(side*.044,y2,.692), .023, zinc,.032,vertices=36)
                pipe("Dark intake bore",(side*.045,y2,.692),(side*.043,y2,.692),.023,mat["dark"],vertices=28)
                line("Short inlet runner",[(side*.192,y2,.665),(side*.225,y2,.658),
                     (side*.277,y2,.587)],.018,cast)
            pipe("Fuel banjo union",(x2,y+.057,.701),(x2,y+.080,.702),.012,brass,vertices=10)
            line("Weber fuel hose",[(x2,y+.076,.703),(side*.121,y+.088,.753),
                       (side*.124,y+.134,.758)],.006,mat["rubber"])
        for i in range(6):
            y=.752+i*.112
            line("Formed exhaust primary",[(side*.347,y,.558),(side*.405,y+.018,.51),
                       (side*.444,y+.041,.439),(side*.403,y+.159,.412),
                       (side*.367,1.406,.377)],.017,tube)
            line("Ignition lead",[(side*.348,.675,.667),(side*.356,y-.037,.692),
                                  (side*.309,y,.715),(side*.294,y,.688)],.0033,mat["rubber"])
            pipe("Spark plug boot",(side*.297,y,.692),(side*.304,y,.718),.0081,mat["trim"],vertices=16)
        pipe("Bakelite distributor tower",(side*.351,.654,.610),(side*.351,.654,.684),.036,spark,vertices=36)
        for i in range(6):
            a=i*math.tau/6
            x,y=side*.351+.025*math.cos(a),.654+.025*math.sin(a)
            pipe("Plug output terminal",(x,y,.680),(x,y,.708),.0065,spark,vertices=18)
        line("Radiator coolant hose",[(side*.420,.585,.522),(side*.456,.629,.565),
             (side*.440,.895,.589),(side*.405,1.115,.610),(side*.391,1.379,.536)],.020,mat["rubber"])
        pipe("Coolant hose clamp",(side*.406,1.106,.613),(side*.405,1.129,.611),.021,zinc,vertices=40)
        box("Air filter side heat shield",(side*.443,1.070,.584),(.019,.622,.211),cast,.010,(0,side*.13,0))
        for i in range(12):
            y=.810+i*.042
            line("Stamped heat shield swage",[(side*.45,y,.508),(side*.449,y,.662)],.0029,zinc)
    line("Cadmium-plated throttle shaft",[(0,.634,.764),(0,1.325,.764)],.007,zinc)
    for y in (.79,.991,1.19):
        line("Throttle link crossbar",[(-.137,y,.746),(0,y,.764),(.137,y,.746)],.005,brass)
    pipe("Service oil catch tank",(.32,1.473,.394),(.32,1.473,.611),.056,cast,vertices=48)
    pipe("Oil reservoir cap",(.32,1.473,.609),(.32,1.473,.629),.036,wrinkle,vertices=40)
    pipe("Alternator body",(-.25,1.489,.574),(-.25,1.605,.574),.051,cast,vertices=40)
    for j in range(6):
        a=j*math.tau/6
        x,z=-.25+.043*math.cos(a),.574+.043*math.sin(a)
        line("Alternator cooling slot",[(x,1.50,z),(x,1.588,z)],.004,mat["dark"])
