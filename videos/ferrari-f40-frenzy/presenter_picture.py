"""Render the presenter pickups against the original F40 master and YUB stages."""
import argparse
import math
from pathlib import Path
import sys

from mathutils import Euler, Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from picture import ROOT, FPS, area, box, bpy, build, camera, horizontal_text, pose, surface

sys.path.insert(0,str(ROOT/"assets/characters/yub-presenter"))
from motion import append, ease, pose as act

# Zero-based, end-exclusive. Each pickup replaces an equal stretch of the approved edit.
PICKUPS = {
    "entrance": (0,36,"hero"),
    "interior": (36,68,"cabin"),
    "factory": (90,136,"factory"),
    "orders": (210,270,"orders"),
    "phone": (300,360,"phone"),
    "price": (420,472,"receipt"),
    "departure": (510,552,"hero"),
}


def page(scene, label, amount, font):
    paper = surface("Ivory order stock",(.73,.68,.56),.74)
    ink = surface("Document ink",(.035,.026,.023),.70)
    board = box("Presenter | sales sheet",(0,0,0),(.251,.178,.001),paper)
    for i,(line,size) in enumerate(((label,.013),(amount,.024),("YUB • RECONSTRUCTION",.007))):
        text = horizontal_text("Sales sheet | "+line,line,(0,.054-i*.043,.0014),size,ink,font)
        text.parent = board
    for y in (-.051,-.063):
        rule = box("Printed form line", (0,y,.001),(.18,.0009,.0002),ink)
        rule.parent = board
    return board


def phone_cord(scene):
    data = bpy.data.curves.new("Sales | moving telephone cord","CURVE")
    data.dimensions = "3D"
    data.bevel_depth = .0033
    data.bevel_resolution = 3
    data.materials.append(scene.objects["Sales | handset"].data.materials[0])
    spline = data.splines.new("POLY")
    spline.points.add(63)
    cord = bpy.data.objects.new(data.name,data)
    scene.collection.objects.link(cord)
    for obj in scene.objects:
        if obj.name.startswith("Sales | coiled telephone cord"):
            obj.hide_render = True
    return spline


def answer_phone(scene,controls,t,u,cord):
    location = Vector((.32,.60,0))
    handset = scene.objects["Sales | handset"]
    base = Vector((.51,.145,1.09))
    lift = ease((u-.31)*1.7)
    grip = ease(u*4.0)
    palm = base.lerp(Vector((.45,.52,1.53)),lift)
    hand_target = palm-location+Vector((0,.018,.03))
    resting = Vector((.29,-.12,.93))
    act(controls,t,location,gesture="React in disbelief",intensity=.29*lift,
        gaze=.33*lift,down=.21*(1-lift),targets=(None,resting.lerp(hand_target,grip)))
    handset.location = palm
    handset.rotation_euler = Euler((.17*lift,-1.28*lift,.25*lift))
    start = Vector((.66,.102,1.044))
    tip = handset.location + handset.rotation_euler.to_matrix() @ Vector((.126,0,0))
    for i,point in enumerate(cord.points):
        a = i/(len(cord.points)-1)
        coil = .013*math.sin(math.pi*a)**.4
        phase = math.tau*a*8
        coord = start.lerp(tip,a) + Vector((coil*math.cos(phase),
                  -.095*math.sin(math.pi*a)+coil*math.sin(phase),-.048*lift*math.sin(math.pi*a)))
        point.co = (*coord,1)


def drive(scene,root,distance,time):
    root.location.y = -distance
    scene.objects["F40 | Sprung body"].rotation_euler.x = .018*math.sin(time*3.4)
    for corner in ("FL","FR","RL","RR"):
        scene.objects[f"F40 | {corner} roll X"].rotation_euler.x = distance/(.30 if corner[0]=="F" else .32)
    for side in ("L","R"):
        root[f"headlamp_{side}"] = ease(time*5)
    root.update_tag()


def place(shot, scene, root, controls, cam, first, end, frame, paper, activity):
    t = (frame-first)/FPS
    u = t/((end-first)/FPS)
    if shot=="entrance":
        x=1.54+.34*(1-ease(u))
        y=.24-1.00*u
        act(controls,t,(x,y,0),yaw=-.11-.19*ease(u),gesture="React in disbelief",
            intensity=.58*ease((u-.36)*2),pace=.95*(1-.65*ease((u-.74)*4)),gaze=-.67*ease(u))
        eye=(3.4-u*.20,-5.48+u*.30,1.50)
        target=(.38,-.37,.99)
        lens=38
    elif shot=="interior":
        root["headlamp_L"] = 0.0
        scene.objects["F40 | Window.002"].hide_render=True
        act(controls,t,(1.16,-.08,0),yaw=-1.41,gesture="Inspect interior",
            intensity=.90*ease(u*2.2),gaze=.14)
        eye=(2.94,-1.97+.23*u,1.64-.20*u)
        target=(.75,-.19,1.04-.09*u)
        lens=40
    elif shot=="factory":
        from picture import pose_assembly
        pose_assembly(activity,frame+1)
        act(controls,t,(1.73,.68-1.21*u,0),yaw=-.11,gesture="Point at car",
            intensity=.86*ease((u-.36)*2),pace=.75,gaze=-.64*ease(u),
            targets=((-.42,-.25,1.22),None) if u>.82 else None)
        eye=(3.5-.25*u,-4.22+.72*u,1.70)
        target=(.76,.18-.36*u,.96)
        lens=38
    elif shot=="phone":
        answer_phone(scene,controls,t,u,paper)
        eye=(1.32-.16*u,-1.33+.13*u,1.47+.06*u)
        target=(.40,.23,1.22+.11*ease(u))
        lens=48
    elif shot in ("orders","price"):
        if shot=="orders":
            act(controls,t,(0,.68,0),yaw=-.10,gesture="Hold document",
                intensity=ease((u+.1)*1.6),gaze=.22*ease(u),down=.10-.29*ease(u))
            eye=(-.57+.21*u,-1.43,1.53)
            target=(0,.20,1.25)
        else:
            lift=ease(u*2.1)
            recoil=ease((u-.46)*2.2)
            act(controls,t,(0,.69+.09*recoil,0),yaw=.08,gesture="React in disbelief",
                intensity=(.18+.69*recoil),down=.28-.28*recoil,gaze=-.27*recoil,
                targets=((-.18,-.38,.99+.20*lift),(.13+.15*recoil,-.38,1.00+.24*lift)))
            eye=(.48-.18*u,-1.08+.16*u,1.39+.11*u)
            target=(.01,.21,1.29)
        lens=57 if shot=="price" else 51
        bpy.context.view_layer.update()
        l=controls["Hand.L"].matrix_world @ Vector((0,-.013,-.043))
        r=controls["Hand.R"].matrix_world @ Vector((0,-.013,-.043))
        paper.rotation_euler = Euler((.38+.79*ease(u*1.7),.07*math.sin(t*2),
                                      math.atan2((r-l).y,(r-l).x)))
        paper.location = l + paper.rotation_euler.to_matrix() @ Vector((.115,-.010,.004))
    else:
        move=max(0,t-.29)
        distance=2.25*move**2
        drive(scene,root,distance,move)
        act(controls,t,(1.35+.65*ease(u),-.48+.55*ease(u),0),yaw=-1.06-.34*ease(u),
            gesture="Step back",intensity=.7*ease(u*2),pace=-.66*math.sin(math.pi*u),gaze=.30)
        eye=(2.4+.66*u,-4.82-.36*u,1.31-.16*u)
        target=(.44,-.49-distance*.35,.92)
        lens=36
    cam.data.lens=lens
    pose(cam,eye,target,target)


def render(args):
    args.out.mkdir(parents=True,exist_ok=True)
    for shot in args.shots:
        first,end,stage=PICKUPS[shot]
        scene,root,activity=build(stage,args)
        scene.render.threads_mode="FIXED"
        scene.render.threads=args.threads
        scene.cycles.adaptive_min_samples=min(3,args.samples)
        scene.cycles.max_bounces=4
        scene.cycles.diffuse_bounces=2
        scene.cycles.glossy_bounces=2
        scene.cycles.sample_clamp_indirect=2.5
        scene.view_settings.exposure -= .45 if stage in ('hero','cabin','factory') else .10
        scene.view_settings.look="AgX - Medium High Contrast"
        scene.render.image_settings.compression=8
        cam=camera("YUB presenter | "+shot,40,10)
        scene.camera=cam
        controls=append()
        if shot in ("orders","phone","price"):
            if shot=="phone":
                paper=phone_cord(scene)
            else:
                paper=page(scene,"F40 / ALLOCATION" if shot=="orders" else "1990 / REPORTED SALE",
                           "WAITING LIST" if shot=="orders" else "£1,000,000",
                           bpy.data.fonts.load(str(args.font),check_existing=True))
            for obj in scene.objects:
                if obj.name.startswith(("Sales | document","Sales | figure","Sales | reconstruction","Sales | form rule")):
                    obj.hide_render=True
            wood = surface("Office | walnut trim",(.065,.027,.014),.55)
            frost = surface("Office | cold glazed pane",(.13,.20,.26),.35,
                            **{"Emission Color":(.14,.20,.28,1),"Emission Strength":.6})
            box("Sales office back wall rail",(0,2.95,1.06),(7,.055,.085),wood,.008)
            box("Sales office glazed partition",(-.64,2.95,1.89),(1.53,.045,1.30),frost,.025)
            for x in (-1.40,-.64,.12):
                box("Partition mullion",(x,2.91,1.89),(.047,.058,1.38),wood,.008)
            for z in (1.24,1.85,2.54):
                box("Partition transom",(-.64,2.91,z),(1.59,.058,.047),wood,.008)
            area("Presenter office key",(-.88,-1.28,2.50),(0,.38,1.45),86,(1,.88,.79),1.5,.95,110)
            area("Cool glass edge key",(.84,.76,2.09),(0,.4,1.47),50,(.68,.81,1),1,.48,110)
        else:
            paper=None
            area("Presenter portrait bounce",(2.9,-2.70,2.18),(1.32,-.25,1.38),
                 63,(1,.88,.81),1.75,1.18,115)
        if args.preview:
            frames=sorted({first, (first+end)//2, end-1})
        else:
            frames=range(first,end,args.step)
        for frame in frames:
            place(shot,scene,root,controls,cam,first,end,frame,paper,activity)
            scene.render.filepath=str(args.out/f"{frame:04d}.png")
            bpy.ops.render.render(write_still=True)
            print(f"YUB presenter {shot} {frame}",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--master",type=Path,default=ROOT/"assets/vehicles/ferrari-f40/ferrari-f40.blend")
    parser.add_argument("--font",type=Path,default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    parser.add_argument("--scale",type=int,default=50)
    parser.add_argument("--samples",type=int,default=12)
    parser.add_argument("--threads",type=int,default=7)
    parser.add_argument("--step",type=int,choices=(1,2,3),default=1)
    parser.add_argument("--preview",action="store_true")
    parser.add_argument("--shots",nargs="+",choices=PICKUPS,default=list(PICKUPS))
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    args.out=args.out.resolve()
    render(args)
