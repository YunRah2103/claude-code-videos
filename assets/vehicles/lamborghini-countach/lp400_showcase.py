"""Render the authored LP400 or the LP400 and the verified McLaren F1 together."""
from argparse import ArgumentParser
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
sys.path.insert(0, str(HERE))

from assets.lighting.yub_cinematic import camera
from assets.materials.yub_cinematic import area
from assets.vehicles.road_car_showcase import pose, setup
from lp400_master import TITLE

SHOTS = {
    "Front": ((3.58,-5.50,1.47),(0,-.21,.54),(.55,-1.05,.56),48,8),
    "Rear": ((-3.55,5.50,1.49),(0,.17,.54),(-.49,1.28,.61),48,8),
    "Interior": ((.93,.330,1.013),(.18,-.47,.671),(.39,-.47,.720),29,10),
    "Engine": ((-1.18,2.85,2.12),(0,.98,.58),(.01,.99,.68),48,10),
}
F1_COLLECTION = "McLaren F1 | Wire Wheels Club YUB master"


def append(path, name):
    with bpy.data.libraries.load(str(path.resolve()), link=False) as (source, destination):
        if name not in source.collections:
            raise ValueError(f"{path} has no collection named {name}")
        destination.collections = [name]
    collection = destination.collections[0]
    bpy.context.scene.collection.children.link(collection)
    return collection


def shop_lighting(scene):
    for name, color, factor in (
        ("Key strip softbox",(.90,.95,1.),.71),
        ("Left warm edge",(1.,.91,.81),.66),
        ("Rear blue veil",(.58,.72,1.),.60),
        ("Neutral automotive softbox",(1.,.97,.94),.72),
    ):
        lamp=scene.objects[name].data
        lamp.color=color
        lamp.energy*=factor


def stills(args, scene, root):
    for name in args.shot or SHOTS:
        root["door_L"] = float(name=="Interior")
        root["engine_cover"] = float(name=="Engine")
        root["lamps"] = float(name=="Front" and args.lamps_up)
        root.update_tag()
        bpy.context.view_layer.update()
        eye,target,focus,lens,f_stop=SHOTS[name]
        beam=None
        if name in ("Interior","Engine"):
            beam=area(f"LP400 {name} bounce",eye,target,32 if name=="Interior" else 53,
                      (1.,.94,.87),.82,.58)
        view=camera("LP400 "+name,lens,f_stop)
        pose(view,eye,target,focus)
        scene.camera=view
        scene.render.filepath=str(args.output/f"YUB-Countach-LP400-{name}.png")
        bpy.ops.render.render(write_still=True)
        if beam:
            bpy.data.objects.remove(beam,do_unlink=True)


def motion(args,scene,root):
    f1=append(args.mclaren,F1_COLLECTION).objects["F1 | Placement"]
    f1.location=(1.35,-.49,0.)
    f1.rotation_euler.z=-.13
    root.location=(-1.35,.29,0.)
    root.rotation_euler.z=-.07
    view=camera("YUB paired warehouse dolly",39,8)
    scene.camera=view
    scene.frame_end=5*args.fps
    for frame in range(args.start,(args.end or scene.frame_end)+1):
        scene.frame_set(frame)
        t=(frame-1)/(scene.frame_end-1)
        a=t*t*(3-2*t)
        lamp=min(1.,max(0.,(a-.31)/.30))
        root["lamps"]=lamp*lamp*(3-2*lamp)
        root.update_tag()
        pose(view,(-2.24+4.11*a,-8.08+.19*a,1.43-.21*a),(-.04,-.16,.54),(-.09,-.61,.62))
        scene.render.filepath=str(args.output/f"{frame:04d}.png")
        bpy.ops.render.render(write_still=True)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("master",type=Path)
    parser.add_argument("cache",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--mclaren",type=Path)
    parser.add_argument("--shot",nargs="+",choices=SHOTS)
    parser.add_argument("--lamps-up",action="store_true")
    parser.add_argument("--width",type=int,default=1600)
    parser.add_argument("--samples",type=int,default=24)
    parser.add_argument("--fps",type=int,default=24)
    parser.add_argument("--start",type=int,default=1)
    parser.add_argument("--end",type=int)
    parser.add_argument("--font",type=Path,default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    args.output=args.output.resolve()
    args.output.mkdir(parents=True,exist_ok=True)
    scene=setup(args)
    shop_lighting(scene)
    root=append(args.master,TITLE+" | YUB Master").objects[TITLE+" | Placement"]
    if args.mclaren:
        motion(args,scene,root)
    else:
        stills(args,scene,root)


if __name__=="__main__":
    main()
