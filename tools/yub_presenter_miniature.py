"""A new stylised model fitted to the existing YUB animation controls."""
import math

from tools import yub_presenter_cartoon as cartoon
from tools.yub_presenter_speech import baseball_cap


def install(chain):
    from assets.materials.yub_cinematic import ellipsoid, mesh, surface
    from build import ring_mesh, sweep, tube

    # Keep the joints, wrist contact points and cap. The original body and face meshes
    # are hidden so their proportions and surface details cannot bleed through.
    originals = {name: list(joint.children) for name, joint in chain.items()}
    for children in originals.values():
        for obj in children:
            if obj.type == "MESH":
                obj.hide_render = True

    skin = surface("Miniature | terracotta", (.294,.125,.062), .78,
                   **{"Specular IOR Level": .17})
    white = surface("Miniature | porcelain white shirt", (.71,.69,.64), .76)
    stitch = surface("Miniature | ribbed collar and hems", (.48,.47,.43), .82)
    black = surface("Miniature | graphite denim", (.019,.022,.027), .76)
    sole = surface("Miniature | rubber soles", (.49,.46,.40), .86)
    upper = surface("Miniature | trainers", (.74,.72,.67), .62)
    ink = surface("Miniature | dark chocolate features", (.013,.006,.003), .73)
    glasses = surface("Miniature | satin tortoiseshell", (.061,.030,.018), .52, .12)
    eye_accent = surface("Miniature | eye accent", (.62,.47,.31), .8)

    def attach(parent, obj):
        obj.parent = chain[parent]
        return obj

    def oval(parent, name, pos, axes, mat):
        return attach(parent, ellipsoid("Miniature | "+name,pos,axes,mat))

    def shape(parent, name, profile, mat):
        return attach(parent, ring_mesh("Miniature | "+name,profile,mat))

    def curve(parent, name, points, radii, mat, smooth=True):
        if smooth:
            points, radii = sweep(points, radii)
        return attach(parent, tube("Miniature | "+name,points,radii,mat,sides=8))

    shape("Spine","boxy cotton tee",[
        (-.074,.126,.085,.013),(-.063,.157,.099,.013),(-.038,.157,.100,.011),
        (.048,.152,.100,.009),(.148,.158,.105,.011),(.268,.176,.111,.011),
        (.348,.191,.100,.015),(.382,.182,.094,.012),(.419,.135,.076,.002),
        (.447,.072,.055,-.002),(.448,.057,.045,-.003),
    ],white)
    shape("Spine","neck",[
        (.405,.051,.044,-.003),(.429,.056,.048,-.003),
        (.474,.049,.047,-.002),(.513,.044,.042,-.008),
    ],skin)
    collar = [(.061*math.sin(t*math.tau/40),-.004-.050*math.cos(t*math.tau/40),
               .446-.012*max(0,math.cos(t*math.tau/40))) for t in range(41)]
    curve("Spine","crew collar",collar,[.0047]*41,stitch,False)
    shape("Pelvis","seat of the jeans",[
        (-.132,.125,.077,.015),(-.083,.159,.093,.013),
        (-.002,.153,.091,.014),(.032,.145,.086,.014),
    ],black)

    for side, sign in (("L",-1),("R",1)):
        thigh, shin, ankle = (part+"."+side for part in ("Thigh","Shin","Ankle"))
        shape(thigh,"relaxed-fit thigh",[
            (-.455,.054,.060,.000),(-.410,.064,.065,.001),
            (-.321,.070,.071,.006),(-.201,.077,.075,.012),
            (-.051,.083,.085,.011),(.057,.077,.078,.007),
        ],black)
        shape(shin,"tapered denim leg",[
            (-.399,.053,.053,.001),(-.382,.058,.056,.001),(-.299,.059,.060,.002),
            (-.191,.061,.061,.008),(-.064,.066,.064,.003),(.030,.063,.062,.001),
        ],black)
        oval(ankle,"flat sneaker sole",(0,-.061,-.054),(.071,.124,.018),sole)
        oval(ankle,"rounded leather sneaker",(0,-.063,-.023),(.068,.118,.047),upper)
        for i in range(3):
            y = -.069-.019*i
            curve(ankle,"sneaker lacing",[(-.025,y,.015),(0,y-.005,.021),(.025,y,.015)],
                  [.0019]*3,white)
        arm, elbow, hand = (part+"."+side for part in ("Upper arm","Forearm","Hand"))
        shape(arm,"short cotton sleeve",[
            (-.135,.055,.058,0),(-.117,.060,.063,0),(-.074,.064,.067,0),
            (.001,.060,.057,0),(.037,.043,.047,0),
        ],white)
        shape(arm,"upper arm",[
            (-.293,.038,.039,0),(-.253,.047,.047,0),(-.191,.051,.050,0),
            (-.118,.050,.051,0),(-.094,.038,.040,0),
        ],skin)
        shape(elbow,"forearm",[
            (-.248,.028,.026,0),(-.208,.032,.031,0),(-.141,.038,.035,-.002),
            (-.054,.045,.043,-.001),(.026,.043,.041,0),
        ],skin)
        oval(hand,"sculpted hand",(0,-.005,-.052),(.035,.023,.066),skin)
        oval(hand,"rounded thumb",(sign*.028,-.014,-.041),(.015,.016,.030),skin)

    shape("Head","soft square head",[
        (-.084,.024,.041,-.001),(-.074,.056,.067,-.008),(-.056,.073,.086,-.006),
        (-.024,.092,.095,.001),(.015,.100,.100,.004),(.055,.099,.101,.005),
        (.087,.095,.094,.009),(.115,.083,.084,.012),(.143,.060,.063,.017),
        (.157,.034,.036,.018),(.163,.006,.007,.019),
    ],skin)
    for sign in (-1,1):
        oval("Head","small round ear",(sign*.094,-.001,.009),(.016,.018,.025),skin)
    oval("Head","simple nose",(0,-.099,.011),(.011,.009,.010),skin)

    for sign in (-1,1):
        points = []
        for i in range(49):
            angle = i*math.tau/48
            c, s = math.cos(angle), math.sin(angle)
            x = sign*.043+math.copysign(abs(c)**.76,c)*.033
            z = .033+math.copysign(abs(s)**.76,s)*.020
            points.append((x,-.110+.015*(x/.083)**2,z))
        curve("Head","soft rectangular glasses",points,[.0024]*49,glasses,False)
        curve("Head","glasses temple",[(sign*.074,-.097,.042),(sign*.091,-.061,.039),
              (sign*.102,-.014,.028)], [.0028,.0025,.0018],glasses)
    curve("Head","glasses bridge",[(-.011,-.111,.042),(0,-.113,.046),
          (.011,-.111,.042)],[.0022]*3,glasses)

    eyes = []
    for sign in (-1,1):
        x = sign*.041
        eye = oval("Head","oval eye",(x,-.096,.034),(.0077,.0033,.0099),ink)
        accent = oval("Head","eye glint",(x-.002,-.100,.037),(.0012,.001,.0012),eye_accent)
        curve("Head","arched brow",[(x-.009,-.091,.061),(x,-.097,.064),
              (x+.009,-.091,.062)],[.0018,.0027,.0017],ink)
        eyes.append((eye,accent,x))

    count = cartoon.MOUTH_POINTS
    mouth = attach("Head",mesh("Miniature | drawn smile", [(0,0,0)]*(2*count),
                               [(i,i+1,count+i+1,count+i) for i in range(count-1)],ink))
    baseball_cap(chain["Head"], (), hair=False)
    return mouth, eyes


def act(rig, chain, samples, frame, time, gaze, blink_time):
    smile, eyes = rig
    openness, spread, rounding, emphasis = samples[frame]
    count = cartoon.MOUTH_POINTS
    width = .027*(.88+.16*spread-.19*rounding)
    for i in range(count):
        u = 2*i/(count-1)-1
        thickness = max(0,1-u*u)**.65
        x = u*width
        y = -.098+.0083*u*u
        z = -.031+.009*u*u*(1-.56*rounding)
        smile.data.vertices[i].co = (x,y,z+thickness*(.0013+.002*openness))
        smile.data.vertices[i+count].co = (x,y,z-thickness*(.0018+.012*openness))
    smile.data.update()

    delta = (time-blink_time)/(.076 if time<blink_time else .095)
    blink = math.cos(delta*math.pi/2)**2 if abs(delta)<1 else 0
    for eye, glint, x in eyes:
        eye.location.x = x+.0035*gaze
        eye.scale.z = .0099*(1-.90*blink)
        glint.location.x = eye.location.x-.002
        glint.hide_render = blink>.40
    chain["Head"].rotation_euler.x += .031*emphasis
