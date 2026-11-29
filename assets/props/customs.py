"""Approved gate and inspection desk props."""
import bpy

from assets.materials.yub_cinematic import area, box, ellipsoid, grain, imaged, pipe, quad, surface, text

def light_signal(color, name, strength):
    return surface(name,color,.35,**{"Emission Color":(*color,1),"Emission Strength":strength})


def gate(materials,fonts):
    steel,amber,cream,dark=materials
    red=grain(surface("Scuffed red barricade paint",(.26,.025,.025),.44,.16),147,.29,.004)
    silver=surface("Galvanized panel fasteners",(.36,.39,.42),.26,.80)
    white=grain(surface("Aged pale reflective tape",(.42,.38,.30),.43,.09),182,.37,.002)
    lens=light_signal((.85,.023,.009),"Stop lamp",4)
    y=-2.79
    for x in (-1.72,1.72):
        box("Barrier base plate",(x,y,.03),(.36,.45,.063),steel,.015)
        box("Barrier structural pedestal",(x,y,.47),(.25,.29,.95),amber,.033)
        box("Barrier pedestal front cover",(x,y-.151,.49),(.20,.019,.71),steel,.019)
        for dx in (-.067,.067):
            for z in (.19,.80):
                pipe("Recessed cover bolt",(x+dx,y-.166,z),(x+dx,y-.178,z),.014,silver,vertices=6)
    beam_z=.53
    box("Closed entry barrier",(0,y,beam_z),(3.33,.092,.132),white,.016)
    for i in range(9):
        x=(i-4)*.349
        box("Red reflective lane strip",(x,y-.048,beam_z),(.205,.004,.117),red,.003,
            rotation=(0,.14,0))
        box("Reverse strip",(x,y+.048,beam_z),(.205,.004,.117),red,.003,
            rotation=(0,.14,0))
    box("Hanging restriction sign",(.03,y-.057,.32),(.81,.039,.255),steel,.018)
    text("Barrier face lettering","ENTRY REFUSED",(.03,y-.080,.32),.076,cream,fonts["bold"])
    for x in (-.275,.335):
        pipe("Restriction sign screw",(x,y-.076,.406),(x,y-.092,.406),.013,silver,vertices=8)
    box("Stop lamp housing",(-1.72,y,1.05),(.19,.21,.25),steel,.028)
    ellipsoid("Red signal lens",(-1.72,y-.111,1.05),(.058,.029,.061),lens)
    area("Soft red signal reflection",(-1.70,y-.09,1.02),(-.95,y+.74,.55),16,(1,.10,.04),.16,.12,95)


def desk(assets,fonts):
    center=(7.,0.,.89)
    wood=grain(surface("Aged linoleum desk",(.12,.090,.064),.46),77,.40,.013,
               (.052,.035,.028),(.20,.153,.101))
    mat=grain(surface("Black desk pad",(.037,.044,.046),.54),360,.28,.003)
    steel=surface("Brushed clip and pen trim",(.29,.32,.33),.31,.75)
    rubber=grain(surface("Matte black stamp rubber",(.029,.024,.020),.46),310,.18,.0006)
    walnut=grain(surface("Worn walnut stamp handle",(.18,.082,.040),.32),23,.33,.009,
                 (.062,.026,.017),(.22,.106,.058))
    glove=grain(surface("Black officer glove leather",(.012,.014,.017),.62),245,.24,.0004)
    wool=grain(surface("Midnight wool sleeve",(.021,.027,.037),.70,
                       **{"Sheen Weight":.18}),318,.22,.00035)
    x,y,z=center
    box("Desk front apron",(x,y-.47,z-.066),(1.56,.085,.19),wood,.027)
    box("Desk surface",center,(1.62,1.02,.065),wood,.035)
    box("Working pad",(x,y,z+.038),(.70,.64,.014),mat,.029)
    for i in range(4):
        copy=quad("Paper edge",(x-.009*i,y-.006*i,z+.046+i*.0009),.220,.293,
                  surface(f"Paper edge {i}",(.64+i*.02,.58+i*.02,.44+i*.02),.78))
        copy.rotation_euler[2]=-.10+.019*i
    normal=imaged("Import document",assets/"record.png")
    rejected=imaged("Import document after red impression",assets/"record_rejected.png")
    paper=quad("Top import record",(x,y,z+.051),.220,.293,normal)
    paper.rotation_euler[2]=-.10
    box("Document clip",(x-.012,y+.141,z+.055),(.141,.023,.012),steel,.004,rotation=(0,0,-.1))
    for i in range(3):
        pipe("Pen barrel detail",(x+.149,y-.115+i*.026,z+.059),
             (x+.138,y-.091+i*.025,z+.059),.005,steel)
    pipe("Black inspection pen",(x+.134,y-.092,z+.059),(x+.109,y+.052,z+.059),.0055,rubber)
    pipe("Pen nib",(x+.134,y-.103,z+.059),(x+.134,y-.091,z+.059),.0011,steel,.0042)
    root=bpy.data.objects.new("Rejection stamp with gloved hand",None)
    bpy.context.collection.objects.link(root)
    def attach(o):
        o.parent=root
        return o
    attach(box("Vulcanised stamp face",(0,0,.006),(.158,.052,.012),rubber,.006))
    attach(box("Impression block",(0,0,.021),(.163,.058,.021),walnut,.008))
    attach(pipe("Stamp neck",(0,0,.024),(0,0,.075),.019,walnut,.020,24))
    attach(ellipsoid("Dark turned walnut handle",(0,0,.092),(.050,.025,.028),walnut))
    attach(ellipsoid("Leather palm",(.075,.022,.108),(.053,.044,.027),glove))
    for i in range(4):
        pos=(.022+i*.021,-.024-i*.004,.093+i*.004)
        o=attach(ellipsoid("Finger curled around handle",pos,(.011,.029,.010),glove))
        o.rotation_euler[2]=-.59-i*.06
    o=attach(ellipsoid("Gloved thumb",(.007,.038,.094),(.040,.014,.016),glove))
    o.rotation_euler[2]=.28
    attach(pipe("Forearm in uniform wool",(.119,.047,.114),(.333,.147,.146),.053,wool,.072))
    attach(pipe("Tailored cuff",(.104,.042,.111),(.133,.053,.118),.044,wool,.055))
    area("Large warm desk practical",(x-.25,y+.18,z+.67),(x,y,z),15,(1,.76,.51),.32,.24,102)
    area("Cool window bounce",(x+.51,y+.59,z+.65),(x,y,z),8,(.49,.67,1),.60,.46,95)
    return root,paper,normal,rejected

