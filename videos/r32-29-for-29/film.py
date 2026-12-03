"""Render native vertical frames using the licensed R32 and YUB proving ground."""
import argparse
import importlib.util
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from assets.materials.yub_cinematic import area, box, surface

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("--first", type=int, default=0)
parser.add_argument("--last", type=int, default=599)
parser.add_argument("--width", type=int, default=1080)
parser.add_argument("--samples", type=int, default=32)
parser.add_argument("--no-denoise", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
args.output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
stage_file = ROOT / "assets/environments/automotive-test-track/stage.py"
spec = importlib.util.spec_from_file_location("track", stage_file)
stage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stage)
stage.build(120)
master = ROOT / "assets/vehicles/nissan-r32-gtr/nissan-r32-gtr.blend"
with bpy.data.libraries.load(str(master)) as (src, dst):
    dst.collections = ["Nissan Skyline R32 GT-R | YUB Master"]
scene.collection.children.link(dst.collections[0])
root = bpy.data.objects["R32 | Placement"]
body = bpy.data.objects["R32 | Sprung body"]
wheels = [bpy.data.objects[f"R32 | {corner} roll X"] for corner in ("FL","FR","RL","RR")]
steering = [bpy.data.objects[f"R32 | {corner} steer Z"] for corner in ("FL","FR")]
wet = bpy.data.materials["Track | fine asphalt"].node_tree.nodes["Principled BSDF"]
wet.inputs["Roughness"].default_value = .23
wet.inputs["Coat Weight"].default_value = .55
scene.world = bpy.data.worlds.new("Blue hour")
scene.world.color = (.16,.19,.27)
for x, tint in [(-5,(.59,.78,1)),(5,(1,.55,.29))]:
    lamp = surface("Pit strip",tint,.3,**{"Emission Color":(*tint,1),"Emission Strength":5})
    for y in range(-8,-115,-12):
        area("Pit flood",(x,y,4),(0,y,.2),1600,tint,2,7)
        box("Luminous housing",(x,y,3.9),(.13,3,.10),lamp)
bpy.ops.object.camera_add()
cam = bpy.context.object
scene.camera = cam
cam.data.lens = 27
scene.render.engine = "CYCLES"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = not args.no_denoise
scene.render.use_persistent_data = True
scene.render.resolution_x = args.width
scene.render.resolution_y = round(args.width*16/9)
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 97
# Each cut resets the carriage along the same illuminated pit straight.
starts = [0,38,90,157,210,263,345,400,480,551,600]
eyes = [(3.9,-5,.43),(-3.8,-5.9,1.1),(3.4,-5.6,1.7),(-5.4,2,2.3),
        (-3,-5.2,.67),(2.7,5.6,.95),(-3.7,-4.8,1.3),(3,5.4,1.6),
        (-2.9,-6,.62),(-4,1.1,.64)]
for f in range(args.first,args.last+1):
    shot = max(i for i,start in enumerate(starts[:-1]) if start<=f)
    local = (f-starts[shot])/30
    u = (f-starts[shot])/(starts[shot+1]-starts[shot])
    y = -27-local*20
    x = .8*math.sin(u*1.5) if shot==5 else 0
    root.location = (x,y,0)
    root.rotation_euler.z = .08*math.cos(u*1.5) if shot==5 else 0
    body.rotation_euler.y = .027*math.sin(u*math.pi) if shot==5 else 0
    for wheel in wheels:
        wheel.rotation_euler.x = local*20/.316
    for hub in steering:
        hub.rotation_euler.z = root.rotation_euler.z*.6
    dx,dy,dz = eyes[shot]
    dx *= 1.23
    dy += u*(9 if shot in (0,9) else 1.1)
    cam.location = (x+dx,y+dy,dz)
    target = Vector((x,y-.1,.68))
    cam.rotation_euler = (target-cam.location).to_track_quat("-Z","Y").to_euler()
    scene.render.filepath = str(args.output.resolve()/f"{f:04}.jpg")
    bpy.ops.render.render(write_still=True)
