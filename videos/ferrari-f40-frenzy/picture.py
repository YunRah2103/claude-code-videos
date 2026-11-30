"""YUB 006: native portrait Cycles shots using the checked-in F40 master."""
import argparse, math, sys
from pathlib import Path
from types import SimpleNamespace
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/"assets/vehicles/ferrari-f40"))
from showcase import setup, pose
from asset import append
from assets.lighting.yub_cinematic import camera, colour_grade
from assets.materials.yub_cinematic import area, box, grain, surface, quad, pipe, text, aim
from assets.environments.coastal_road.stage import coast
from assets.environments.period_motor_sales.stage import assembly_lane, dress_desk, pose_assembly, pose_desk

FPS=30
FRAMES=720
# frame, stage, start/end camera position, focus, lens
SHOTS=[
 (1,"hero",(3.15,-5.15,1.10),(2.9,-4.9,.95),(0,-.23,.55),52),
 (37,"cabin",(1.55,-.21,1.23),(1.43,-.31,1.13),(.20,-.27,.66),47),
 (91,"factory",(3.5,-6.2,2.1),(2.9,-5.8,2.04),(0,1.0,.57),42),
 (151,"factory",(3.3,6.0,2.1),(2.9,5.7,1.95),(.2,2.0,.65),35),
 (211,"orders",(.22,-.54,1.68),(.19,-.40,1.50),(.03,.0,.97),48),
 (271,"phone",(.64,-.48,1.52),(.53,-.37,1.45),(.50,.10,1.0),54),
 (361,"sale",(-3.3,5.3,1.3),(-3.0,5.0,1.15),(0,.28,.61),49),
 (421,"receipt",(.17,-.54,1.64),(.12,-.39,1.50),(0,0,.98),50),
 (511,"road",(2.15,-5.6,1.05),(2.6,-5.2,.92),(0,-.3,.55),47),
 (601,"road",(-2.3,5.6,1.2),(-2.6,5.2,1.0),(0,.24,.60),47),
]
PREVIEWS=[1,48,110,169,223,293,374,437,535,640]

def configure(scene,args):
    scene.render.engine="CYCLES"
    scene.cycles.samples=args.samples
    scene.cycles.use_denoising=True
    scene.cycles.adaptive_threshold=.09
    scene.cycles.adaptive_min_samples=2
    scene.cycles.max_bounces=6
    scene.render.resolution_x=1080
    scene.render.resolution_y=1920
    scene.render.resolution_percentage=args.scale
    scene.render.fps=FPS
    scene.render.image_settings.file_format="PNG"
    scene.render.use_persistent_data=True
    colour_grade(scene)

def horizontal_text(name, body, loc, size, material, font):
    data=bpy.data.curves.new(name,"FONT")
    data.body=body; data.size=size; data.font=font
    data.align_x="CENTER"; data.align_y="CENTER"
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.location=loc
    obj.data.materials.append(material)
    return obj

def office_set(font, mode):
    wood=grain(surface("Sales | walnut",(.11,.052,.026),.32),8,.27,.005)
    paper=grain(surface("Sales | ivory stock",(.75,.68,.53),.76),180,.10,.001)
    ink=surface("Sales | ink",(.022,.024,.027),.84)
    black=grain(surface("Sales | black Bakelite",(.018,.019,.020),.27),170,.16,.002)
    brass=surface("Sales | brass",(.45,.31,.11),.29,.7)
    wall=grain(surface("Sales | plaster",(.24,.22,.18),.72),22,.2,.012)
    box("Sales | floor",(0,0,-.08),(8,8,.16),wood)
    box("Sales | wall",(0,3.1,1.65),(8,.2,3.3),wall)
    box("Sales | desk",(0,0,.91),(2.1,1.25,.10),wood,.035)
    for x in (-.9,.9):
        for y in (-.46,.46):
            box("Sales | desk leg",(x,y,.43),(.11,.11,.86),wood,.018)
    for i in range(6):
        q=quad("Sales | stacked forms",(-.32+i*.012,.05+i*.008,.963+i*.002),.30,.39,paper)
        q.rotation_euler.z=.03*i
    quad("Sales | reconstruction document",(0,0,.979),.42,.52,paper)
    horizontal_text("Sales | document heading","FERRARI F40",(0,.155,.981),.035,ink,font)
    horizontal_text("Sales | document label","REPORTED SALE / 1990" if mode=="receipt" else "PURCHASE ENQUIRY",(0,.089,.981),.023,ink,font)
    horizontal_text("Sales | figure","£1,000,000" if mode=="receipt" else "F40 / WAITING LIST",(0,-.025,.981),.045 if mode=="receipt" else .026,ink,font)
    horizontal_text("Sales | reconstruction notice","RECONSTRUCTION",(0,-.18,.981),.019,ink,font)
    for i in range(4):
        box("Sales | form rule",(0,-.07-i*.022,.981),(.28,.001,.001),ink)
    box("Sales | period telephone base",(.51,.10,1.01),(.28,.22,.095),black,.035)
    box("Sales | handset",(.51,.145,1.09),(.29,.065,.065),black,.027)
    for i in range(12):
        x=.43+(i%3)*.056; y=.02+(i//3)*.032
        box("Sales | telephone keypad",(x,y,1.065),(.034,.024,.009),brass,.004)
    for i in range(15):
        a=i*.55
        p=(.66+.013*math.cos(a),.10+i*.008,1.04+.013*math.sin(a))
        q=(.66+.013*math.cos(a+.55),.10+(i+1)*.008,1.04+.013*math.sin(a+.55))
        pipe("Sales | coiled telephone cord",p,q,.005,black)
    area("Sales | warm paper key",(-.65,-.5,2.0),(0,0,.97),95,(1,.82,.61),.65,.45,110)
    area("Sales | cool window",(.7,1.2,2.5),(0,0,.97),180,(.65,.78,1),1.4,.9,100)
    area("Sales | bounce",(1.5,-1.3,1.65),(0,0,.97),65,(1,.93,.85),1.2,.7,110)

def build(stage,args):
    if stage in ("hero","cabin","factory","sale"):
        scene,root,hood=setup(SimpleNamespace(samples=args.samples,width=1080,fps=FPS,
            cache=args.cache,font=args.font,master=args.master))
        configure(scene,args)
        for obj in scene.objects:
            if obj.name.startswith(("Bay lettering","Bay sign backing","Impact bollard","Bollard cap","Bollard base")):
                obj.hide_render=True
        if stage=="cabin":
            scene.objects["F40 | Window.002"].hide_render=True
        if stage=="factory":
            col=root.users_collection[0]
            # Unmodified linked geometry, spaced along the warehouse production lane.
            for i,(x,y) in enumerate(((-2.2,3.9),(2.2,3.9),(0,7.9))):
                inst=bpy.data.objects.new("F40 | factory instance "+str(i+1),None)
                scene.collection.objects.link(inst)
                inst.instance_type="COLLECTION";inst.instance_collection=col
                inst.location=(x,y,0)
        activity = assembly_lane(scene) if stage == "factory" else None
        return scene, root, activity
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    configure(scene,args)
    if stage=="road":
        coast(args.cache)
        col=append(args.master)
        area("F40 tracking key",(2,-3,4),(0,0,.5),2100,(1,.88,.75),5,3,110)
        area("F40 tracking rim",(-3,2,3),(0,0,.5),1700,(.65,.78,1),4,2,110)
        scene.view_settings.exposure=.2
        return scene, col.objects["F40 | Placement"], None
    font=bpy.data.fonts.load(str(args.font))
    office_set(font,stage)
    scene.view_settings.exposure=-1.65
    return scene, None, dress_desk(scene)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--master",type=Path,default=ROOT/"assets/vehicles/ferrari-f40/ferrari-f40.blend")
    p.add_argument("--font",type=Path,default=Path("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf"))
    p.add_argument("--scale",type=int,default=50)
    p.add_argument("--samples",type=int,default=16)
    p.add_argument("--start",type=int,default=1)
    p.add_argument("--end",type=int,default=FRAMES)
    p.add_argument("--preview",action="store_true")
    p.add_argument("--step",type=int,default=1)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    args.out=args.out.resolve();args.cache=args.cache.resolve();args.out.mkdir(parents=True,exist_ok=True)
    frames=PREVIEWS if args.preview else range(args.start,args.end+1,args.step)
    stage0=None
    for frame in frames:
        index=max(i for i,s in enumerate(SHOTS) if frame>=s[0])
        start,stage,a,b,focus,lens=SHOTS[index]
        end=SHOTS[index+1][0] if index+1<len(SHOTS) else FRAMES+1
        u=(frame-start)/(end-start)
        if stage!=stage0:
            scene, root, activity = build(stage,args)
            cam=camera("YUB 006 | camera",lens,7.1)
            scene.camera=cam
            stage0=stage
        pivot=Vector((0,0,0))
        if stage=="road":
            t=(frame-511)/FPS
            speed=12.0
            root.location=(0,-25-speed*t,0)
            root["headlamp_L"]=1.0; root["headlamp_R"]=1.0; root.update_tag()
            for name,offset in (("F40 tracking key",(2,-3,4)),("F40 tracking rim",(-3,2,3))):
                lamp=scene.objects[name]
                lamp.location=root.location+Vector(offset)
                aim(lamp,root.location+Vector((0,0,.5)))
            pivot=root.location.copy()
            for corner in ("FL","FR","RL","RR"):
                roll=scene.objects[f"F40 | {corner} roll X"]
                roll.rotation_euler.x=speed*t/(.30 if corner[0]=="F" else .32)
                steer=scene.objects[f"F40 | {corner} steer Z"]
                steer.rotation_euler.z=.012*math.sin(t*1.6) if corner[0]=="F" else 0
            body=scene.objects["F40 | Sprung body"]
            body.location.z=.008*math.sin(t*12)
            body.rotation_euler.x=.003*math.sin(t*9)
        if stage == "factory":
            pose_assembly(activity, frame)
        elif stage in ("orders", "phone", "receipt"):
            pose_desk(activity, stage, frame)
        cam.data.lens=lens
        target=pivot+Vector(focus)
        pose(cam,pivot+Vector(a).lerp(Vector(b),u),target,target)
        scene.render.filepath=str(args.out/f"{frame:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("YUB frame",frame,stage,flush=True)

if __name__=="__main__":
    main()
