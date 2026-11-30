"""Build the Blender adaptation of the Phantom Syntopia presenter."""
from pathlib import Path
import math
import random
import sys

import bpy
from mathutils import Vector

DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(DIRECTORY.parents[2]))
sys.path.insert(0, str(DIRECTORY))
from assets.materials.yub_cinematic import ellipsoid, grain, mesh, surface


def smooth(obj):
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def tube(name, points, widths, material, sides=12, flatten=1):
    vertices = []
    for i, (point, width) in enumerate(zip(points, widths)):
        tangent = Vector(points[min(i+1, len(points)-1)]) - Vector(points[max(i-1, 0)])
        tangent.normalize()
        axis = tangent.cross(Vector((0, 1, 0)))
        if axis.length < .01:
            axis = tangent.cross(Vector((1, 0, 0)))
        axis.normalize()
        normal = tangent.cross(axis)
        for j in range(sides):
            angle = math.tau * j / sides
            vertices.append(Vector(point) + width * (math.cos(angle)*axis + flatten*math.sin(angle)*normal))
    faces = [(i*sides+j, i*sides+(j+1)%sides, (i+1)*sides+(j+1)%sides, (i+1)*sides+j)
             for i in range(len(points)-1) for j in range(sides)]
    faces.extend((tuple(reversed(range(sides))),tuple(range(len(vertices)-sides,len(vertices)))))
    return smooth(mesh(name, vertices, faces, material))


def sweep(points, widths):
    """Smooth each lock with interpolated tangents and preserve the tapered ends."""
    points = [Vector(point) for point in points]
    path, radii = [], []
    for i, (a,b) in enumerate(zip(points,points[1:])):
        previous = points[max(i-1,0)]
        following = points[min(i+2,len(points)-1)]
        for j in range(5):
            t = j/5
            path.append((2*a + (b-previous)*t + (2*previous-5*a+4*b-following)*t*t
                         + (-previous+3*a-3*b+following)*t**3)/2)
            radii.append(widths[i]+(widths[i+1]-widths[i])*t)
    return path+[points[-1]],radii+[widths[-1]]


def ring_mesh(name, rings, material, face=False):
    vertices = []
    for z, width, depth, centre in rings:
        for j in range(72):
            angle = math.tau*j/72
            x, front = width*math.sin(angle), math.cos(angle)
            y = centre - depth*front
            if face and front > 0:
                # Shape the bridge and tip as part of the face mesh.
                nose = .026*math.exp(-(x/.016)**2-((z-.008)/.025)**2)
                bridge = .010*math.exp(-(x/.012)**2-((z-.042)/.036)**2)
                sockets = sum(.010*math.exp(-((x-s*.033)/.021)**2-((z-.047)/.014)**2)
                              for s in (-1,1))
                lips = .011*math.exp(-(x/.030)**4-((z+.030)/.013)**2)
                y += (sockets-nose-bridge-lips)*front**3
            vertices.append((x,y,z))
    count = len(rings)
    faces = [(i*72+j,i*72+(j+1)%72,(i+1)*72+(j+1)%72,(i+1)*72+j)
             for i in range(count-1) for j in range(72)]
    faces.extend((tuple(range(71,-1,-1)),tuple(range((count-1)*72,count*72))))
    obj = smooth(mesh(name, vertices, faces, material))
    subdivision = obj.modifiers.new("Smooth continuous surface", "SUBSURF")
    subdivision.levels = 1
    subdivision.render_levels = 1
    return obj


def model():
    coll = bpy.data.collections.new("YUB Presenter")
    bpy.context.scene.collection.children.link(coll)

    def attach(obj, parent):
        for current in list(obj.users_collection):
            current.objects.unlink(obj)
        coll.objects.link(obj)
        obj.parent = parent
        return obj

    def joint(name, position, parent=None):
        obj = bpy.data.objects.new("YUB | "+name, None)
        obj.location = position
        obj.empty_display_size = .045
        return attach(obj,parent)

    def shape(parent, name, pos, sizes, material):
        return attach(ellipsoid(name,pos,sizes,material),parent)

    def cord(parent, name, points, widths, material, flatten=1, interpolate=False):
        if interpolate:
            points, widths = sweep(points,widths)
        return attach(tube(name,points,widths,material,flatten=flatten),parent)

    skin = grain(surface("Skin | warm brown",(.255,.105,.056),.65,
                         **{"Subsurface Weight":.045}),170,.14,.001)
    cotton = grain(surface("White cotton jersey",(.68,.67,.64),.84),270,.25,.0011)
    denim = grain(surface("Black denim",(.019,.021,.026),.81),280,.36,.0016)
    rubber = surface("Off-white sole",(.65,.65,.61),.64)
    frame = surface("Brushed silver frames",(.55,.52,.47),.31,.78)
    dark = surface("Brown iris and lashes",(.042,.018,.011),.49)
    sclera = surface("Eyes | warm sclera",(.34,.29,.25),.49)
    lips = surface("Lips | muted brown rose",(.241,.084,.063),.54)
    crease = surface("Facial creases",(.095,.027,.021),.65)
    hair = [
        surface("Hair | near black %d" % i,(base,base*.87,base*.83),.57,
                **{"Anisotropic":.18,"Specular IOR Level":.12}) for i,base in enumerate((.006,.008,.011,.016))
    ]
    root = joint("Root",(0,0,0))
    pelvis = joint("Pelvis",(0,0,.92),root)
    spine = joint("Spine",(0,0,.038),pelvis)
    head = joint("Head",(0,-.01,.525),spine)
    attach(ring_mesh("Plain cotton T-shirt",[
        (-.060,.135,.089,.010),(-.043,.145,.093,.010),(.05,.137,.086,.009),
        (.20,.147,.098,.014),(.31,.172,.105,.014),(.389,.184,.099,.017),
        (.424,.143,.079,.007),(.443,.064,.052,-.004),(.446,.057,.048,-.004),
    ],cotton),spine)
    shape(pelvis,"Jeans waist",(0,.016,-.025),(.146,.089,.096),denim)
    shape(spine,"Neck",(0,.003,.458),(.052,.053,.106),skin)

    profile = [
        (-.098,.014,.023,-.025),(-.090,.035,.050,-.013),(-.077,.052,.063,-.010),
        (-.061,.064,.070,-.003),(-.044,.072,.078,.002),(-.018,.079,.082,.003),
        (.001,.086,.089,.003),(.023,.090,.092,.007),(.046,.088,.090,.004),
        (.064,.087,.096,.007),(.083,.085,.094,.014),(.103,.078,.084,.020),
        (.127,.061,.062,.022),(.146,.026,.035,.022),(.152,.004,.008,.022),
    ]
    # Densify the control profile before evaluating detailed facial geometry.
    rows = []
    for a,b in zip(profile,profile[1:]):
        rows.extend(tuple(x+(y-x)*i/4 for x,y in zip(a,b)) for i in range(4))
    attach(ring_mesh("Face | continuous jaw, cheeks and nose",rows+[profile[-1]],skin,True),head)
    for s in (-1,1):
        shape(head,"Ear",(s*.083,.005,.007),(.017,.025,.031),skin)
        shape(head,"Ear fold",(s*.095,-.006,.008),(.006,.011,.014),lips)
        shape(head,"Nostril",(s*.010,-.097,-.004),(.006,.003,.0027),crease)
        x=s*.034
        shape(head,"Eye",(x,-.075,.044),(.019,.008,.0055),sclera)
        shape(head,"Iris",(x+s*.001,-.084,.044),(.0067,.0025,.0057),dark)
        cord(head,"Upper eyelid",[(x-.020,-.077,.043),(x-.010,-.084,.050),
            (x+.003,-.086,.051),(x+.017,-.081,.047),(x+.021,-.077,.045)],
            [.0009,.0015,.0016,.0013,.0006],dark)
        brow = joint("Brow "+str(s),(x,-.084,.069),head)
        cord(brow,"Brow",[(-.024,.007,-.003),(-.012,.001,.003),(0,0,.005),
                          (.014,.001,.003),(.024,.007,-.002)],
             [.0005,.0021,.0027,.0018,.0007],hair[0])
        x=s*.045
        outline=[]
        for j in range(49):
            angle = j*math.tau/48
            unit = lambda n: math.copysign(abs(n)**.64,n)
            xx = x + .038*unit(math.cos(angle))
            outline.append((xx,-.107+.015*(abs(xx)/.086)**2,.039+.025*unit(math.sin(angle))))
        cord(head,"Rounded rectangular spectacle rim",outline,[.00155]*49,frame)
        cord(head,"Spectacle temple",[(s*.083,-.091,.053),(s*.091,-.067,.051),
            (s*.098,-.029,.042),(s*.100,.015,.027)],[.0021,.0017,.0016,.0018],frame)
    cord(head,"Spectacle bridge",[(-.010,-.106,.052),(0,-.111,.055),(.010,-.106,.052)],
         [.0012,.00125,.0012],frame)
    shape(head,"Lower lip",(0,-.087,-.036),(.028,.006,.006),lips)
    cord(head,"Mouth",[(-.031,-.079,-.030),(-.015,-.088,-.032),(0,-.094,-.032),
        (.014,-.089,-.031),(.031,-.079,-.028)],[.0008,.0013,.0015,.0012,.0008],crease)

    attach(ring_mesh("Dark layered crown",[
        (-.039,.033,.014,.074),(-.027,.071,.024,.070),(.001,.091,.037,.057),
        (.036,.101,.049,.045),(.069,.106,.070,.023),(.094,.105,.088,.018),
        (.130,.090,.082,.020),(.158,.065,.060,.023),(.177,.030,.034,.021),
        (.181,.006,.008,.029)],hair[0]), head)
    rng = random.Random(98)
    # Layer the swept, parted fringe and longer curved ends over the crown.
    for s in (-1,1):
        for i in range(56):
            u=i/55
            x = .012 + .094*u
            lift=rng.uniform(-.006,.009)
            depth=rng.uniform(-.010,.009)
            pts=[(s*(.006+.036*u),.043+depth,.158+.010*u+lift),
                 (s*(.009+.066*u),-.019+depth,.175-.023*u+lift),
                 (s*x,-.065+depth,.142-.021*u+lift),
                 (s*(x+.014),-.090+.051*u+depth,.094-.036*u+lift),
                 (s*(x+.016-.018*u),-.097+.09*u+depth,.061-.062*u+lift),
                 (s*(x+.003),-.094+.105*u+depth,.058-.092*u+lift)]
            cord(head,"Swept fringe",pts,[.0008,.008,.008,.006,.004,.0004],
                 rng.choice(hair),.58,interpolate=True)
        for i in range(36):
            u=i/35
            z=.038+.087*u
            cord(head,"Layered side and nape",[(s*.068,.031,z+.039),(s*.096,.052,z+.023),
                 (s*.104,.058+.022*u,z-.016),(s*.103,.038+.033*u,z-.050),
                 (s*(.112+.005*u),.004+.083*u,z-.069)],
                 [.003,.008,.007,.006,.0004],rng.choice(hair),.76,interpolate=True)

    for name,s in (("L",-1),("R",1)):
        thigh=joint("Thigh."+name,(s*.078,.013,-.017),pelvis)
        shin=joint("Shin."+name,(0,0,-.43),thigh)
        ankle=joint("Ankle."+name,(0,0,-.405),shin)
        attach(ring_mesh("Denim thigh",[
            (-.454,.050,.056,0),(-.427,.062,.061,0),(-.30,.064,.068,.004),
            (-.17,.071,.072,.008),(-.045,.079,.077,.005),(.024,.065,.069,.006)],denim),thigh)
        attach(ring_mesh("Denim shin",[
            (-.397,.043,.045,0),(-.375,.046,.050,0),(-.27,.047,.052,.007),
            (-.13,.054,.056,.012),(-.043,.059,.058,0),(.023,.058,.057,0)],denim),shin)
        shape(ankle,"White low-top trainer",(0,-.065,-.025),(.061,.127,.054),cotton)
        shape(ankle,"Trainer outsole",(0,-.065,-.051),(.063,.130,.020),rubber)
        for i in range(4):
            y=-.057-i*.014
            cord(ankle,"White shoelace",[(-.021,y,.018),(0,y-.002,.024),(.021,y,.018)],
                 [.0018,.0022,.0018],rubber)

        upper=joint("Upper arm."+name,(s*.162,.007,.370),spine)
        lower=joint("Forearm."+name,(0,0,-.265),upper)
        hand=joint("Hand."+name,(0,0,-.241),lower)
        shape(upper,"Short shirt sleeve",(0,0,-.074),(.056,.059,.109),cotton)
        attach(ring_mesh("Upper arm",[(-.283,.035,.035,0),(-.267,.041,.039,0),
            (-.18,.049,.046,0),(-.09,.047,.045,0),(-.04,.03,.035,0)],skin),upper)
        attach(ring_mesh("Forearm",[(-.254,.025,.021,0),(-.22,.028,.024,0),
            (-.122,.036,.031,0),(-.041,.045,.036,0),(.02,.038,.033,0)],skin),lower)
        shape(hand,"Palm",(0,0,-.039),(.033,.018,.049),skin)
        cord(hand,"Thumb",[(s*.022,0,-.019),(s*.036,-.009,-.040),
                           (s*.039,-.016,-.062)],[.012,.010,.007],skin)
        for i,length in enumerate((.047,.055,.052,.040)):
            x=s*(.020-i*.014)
            finger=joint(f"Finger {i}.{name}",(x,-.002,-.065),hand)
            cord(finger,"Finger",[(0,0,0),(0,-.002,-length*.50),(0,-.009,-length*.91),
                                   (0,-.012,-length)],[.010,.009,.007,.0025],skin)
    coll.asset_mark()
    return coll,root


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model()
    from motion import record_actions
    record_actions()
    bpy.ops.wm.save_as_mainfile(filepath=str(DIRECTORY/"yub-presenter.blend"),compress=True)
