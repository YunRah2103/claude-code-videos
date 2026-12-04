"""YUB 009. Camera coordinates are metres, nose towards negative Y."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from assets.vehicles.road_car_showcase import load, setup
from assets.materials.yub_cinematic import aim, area
from assets.lighting.yub_cinematic import camera

parser=argparse.ArgumentParser()
parser.add_argument("output",type=Path)
parser.add_argument("--first",type=int,default=0)
parser.add_argument("--last",type=int,default=539)
parser.add_argument("--frames",type=int,nargs="+")
parser.add_argument("--width",type=int,default=1080)
parser.add_argument("--samples",type=int,default=24)
parser.add_argument("--no-denoise",action="store_true")
parser.add_argument("--layout",action="store_true")
args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
args.fps=30
args.font=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf")
args.cache=None
scene=setup(args)
scene.render.resolution_y=round(args.width*16/9)
scene.cycles.use_denoising=not args.no_denoise
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=96
scene.view_settings.view_transform="Khronos PBR Neutral"
scene.view_settings.look="None"
scene.view_settings.exposure=-1.55
collection,car=load("lamborghini-countach")
for name in ("Bay lettering","Bay sign backing","Officer rim"):
    if name in scene.objects:
        scene.objects[name].hide_render=True
wheels=[collection.objects[f"LP400 | {key} roll X"] for key in ("FL","FR","RL","RR")]
strip=area("Roof inspection strip",(-1.05,.20,1.8),(0,.15,1.03),68,(1,.96,.90),.09,1.75)
cam=camera("LP400 inspection camera",42,11)
cam.data.dof.use_dof=False
scene.camera=cam
args.output.mkdir(parents=True,exist_ok=True)
layout={}
for frame in args.frames or range(args.first,args.last+1):
    t=frame/30
    travel=.17*t if t<12.5 else .17*12.5+.6*(t-12.5)
    car.location.y=1.7-travel
    for wheel in wheels:
        wheel.rotation_euler.x=travel/.33
    if t<1.50:
        u=t/1.5
        eye=(2.9-.57*u,-4.05+.42*u,.60+.13*u)
        target=(0,-.18,.52)
        lens=35
    elif t<2.8:
        u=(t-1.5)/1.3
        eye=(.78-.18*u,.98,2.18)
        target=(0,.12,1.005)
        lens=42
    elif t<7:
        u=(t-2.8)/4.2
        eye=(.29-.55*u,.48-.12*u,2.18)
        target=(0,.14,1.02)
        lens=40
    elif t<12.5:
        u=(t-7)/5.5
        eye=(-1.6-.6*u,2.6+.65*u,1.44+.13*u)
        target=(0,.58,.83)
        lens=37
    else:
        u=(t-12.5)/5.5
        eye=(-2.85-.38*u,3.65+1.08*u,.77+.21*u)
        target=(0,.33,.51)
        lens=37
    offset=car.location.copy()
    cam.location=Vector(eye)+offset
    cam.data.lens=lens
    aim(cam,Vector(target)+offset)
    strip.location.y=offset.y+.16
    strip.location.x=-1.04+.28*min(1,max(0,(t-2.8)/4.2))
    aim(strip,Vector((0,.14,1.015))+offset)
    bpy.context.view_layer.update()
    if args.layout:
        point=(.19,.16,1.027) if t<7 else (0,1.15,.85)
        uv=world_to_camera_view(scene,cam,Vector(point)+offset)
        layout[frame]=[round(uv.x*1080),round((1-uv.y)*1920)]
    else:
        scene.render.filepath=str((args.output/f"{frame:04}.jpg").resolve())
        bpy.ops.render.render(write_still=True)
if args.layout:
    (args.output/"marker.json").write_text(json.dumps(layout))
