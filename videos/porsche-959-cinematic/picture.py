"""Frame-accurate cinematography for YUB 004, sharing the approved Blender stage."""

from argparse import ArgumentParser
from bisect import bisect_right
import json
import math
from pathlib import Path
import random
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from assets.characters.inspector import officer, officer_at
from assets.environments.coastal_road.stage import coast
from assets.environments.customs_warehouse.stage import warehouse
from assets.environments.government_office.stage import office
from assets.lighting.yub_cinematic import camera, colour_grade, dusk_world, warehouse_haze
from assets.materials.yub_cinematic import aim, area, box, ellipsoid, grain, imaged, quad, surface
from assets.props.customs import desk, gate
from assets.vehicles.porsche_959.asset import car, control, keep_transform

FPS=30
END=720
DURATION=END/FPS


def ease(a,b,t):
    u=min(1.,max(0.,(t-a)/(b-a)))
    return u*u*(3.-2.*u)


def planned(timing):
    lines=timing["lines"]
    return (
        (0.,"blocked"), (1.97,"stamp"), (3.02,"headlight"),(4.16,"wheel"),
        (5.26,"rear"),(6.53,"record"), (7.05,"storage"), (8.62,"calendar"),
        (lines[5]["start"],"office"), (11.68,"draft"), (12.83,"signature"),
        (lines[7]["start"]+.13,"rule"),(15.58,"gate"),(17.25,"ignition"),
        (19.30,"road_front"),(21.32,"road_side"), (22.65,"road_rear"))


def capture(label,builder):
    scene=bpy.context.scene
    old=set(scene.objects)
    result=builder()
    group=bpy.data.collections.new(label)
    scene.collection.children.link(group)
    for obj in set(scene.objects)-old:
        for owner in list(obj.users_collection):
            owner.objects.unlink(obj)
        group.objects.link(obj)
    return group,result


def gate_rig(materials,fonts):
    scene=bpy.context.scene
    existing=set(scene.objects)
    gate(materials,fonts)
    root=control("Gate hinge",(1.72,-2.79,.53))
    bpy.context.view_layer.update()
    for obj in set(scene.objects)-existing-{root}:
        if obj.name.startswith(("Closed entry","Red reflective","Reverse strip",
                               "Hanging restriction","Barrier face","Restriction sign screw")):
            keep_transform(obj,root)
    return root


def storage_cards(assets):
    paper_edge=surface("Dusty inventory desk",(.081,.062,.049),.57)
    clip=surface("Galvanised calendar clip",(.24,.25,.25),.38,.77)
    x,y=.73,-2.29
    box("Calendar walnut stand",(x,y,.42),(.14,.195,.85),paper_edge,.019)
    board=quad("Bay inventory calendar",(x,y-.106,.75),.30,.405,
               imaged("Storage 1993",assets/"storage_1993.png"))
    board.rotation_euler.x=math.pi/2
    box("Inventory board clip",(x,y-.121,.953),(.229,.030,.049),clip,.006)
    pages=[board.data.materials[0],*(imaged(f"Storage {year}",assets/f"storage_{year}.png") for year in (1995,1997,1998))]
    return board,pages


def particulate():
    mat=surface("Dim suspended dust",(.31,.28,.20),.78,
                 **{"Emission Color":(.38,.34,.25,1),"Emission Strength":.11})
    rng=random.Random(24004)
    return [ellipsoid("Dust in raking overhead light",(rng.uniform(-1.65,1.65),rng.uniform(-2.02,2.31),
                         rng.uniform(.30,2.26)),(size,size,size),mat)
            for size in (rng.uniform(.0007,.0023) for _ in range(45))]


def dust_coat(paint):
    nodes=paint.node_tree.nodes
    link=paint.node_tree.links
    shader=nodes.get("Principled BSDF")
    base=shader.inputs["Base Color"].default_value[:]
    roughness=shader.inputs["Roughness"].default_value
    coords=nodes.new("ShaderNodeTexCoord")
    noise=nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=48
    noise.inputs["Roughness"].default_value=.75
    noise.inputs["Detail"].default_value=3
    link.new(coords.outputs["Object"],noise.inputs["Vector"])
    normal=nodes.new("ShaderNodeSeparateXYZ")
    link.new(nodes.new("ShaderNodeNewGeometry").outputs["Normal"],normal.inputs[0])
    top=nodes.new("ShaderNodeMath")
    top.operation="MAXIMUM"
    top.inputs[1].default_value=0
    link.new(normal.outputs["Z"],top.inputs[0])
    mottling=nodes.new("ShaderNodeMath")
    mottling.operation="MULTIPLY"
    link.new(noise.outputs["Fac"],mottling.inputs[0])
    link.new(top.outputs[0],mottling.inputs[1])
    amount=nodes.new("ShaderNodeMath")
    amount.operation="MULTIPLY"
    link.new(mottling.outputs[0],amount.inputs[0])
    blend=nodes.new("ShaderNodeMixRGB")
    blend.inputs[1].default_value=base
    blend.inputs[2].default_value=(.18,.158,.132,1)
    link.new(amount.outputs[0],blend.inputs[0])
    link.new(blend.outputs[0],shader.inputs["Base Color"])
    scratch=nodes.new("ShaderNodeMapRange")
    scratch.inputs["To Min"].default_value=roughness
    scratch.inputs["To Max"].default_value=.64
    link.new(amount.outputs[0],scratch.inputs["Value"])
    link.new(scratch.outputs[0],shader.inputs["Roughness"])
    return amount.inputs[1]


def setup(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=args.samples
    scene.cycles.use_denoising=True
    scene.cycles.adaptive_threshold=.10
    scene.cycles.adaptive_min_samples=min(args.samples,4)
    scene.cycles.max_bounces=6
    scene.cycles.diffuse_bounces=2
    scene.cycles.glossy_bounces=3
    scene.cycles.transmission_bounces=5
    scene.cycles.volume_bounces=0
    scene.cycles.sample_clamp_indirect=3
    scene.render.use_persistent_data=True
    scene.render.resolution_x=1080
    scene.render.resolution_y=1920
    scene.render.resolution_percentage=args.scale
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGB"
    scene.render.image_settings.compression=9
    scene.render.fps=FPS
    scene.frame_end=END
    colour_grade(scene)
    night=scene.world
    twilight=dusk_world()
    fonts={"bold":bpy.data.fonts.load("/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf")}
    vehicle_asset=car(args.assets/"87_porsche_959_WWC.fbx")
    bay,materials=capture("Approved customs bay",lambda:warehouse(args.assets,fonts))
    capture_haze,_=capture("Local warehouse haze",warehouse_haze)
    gate_group,hinge=capture("Inspection barrier",lambda:gate_rig(materials,fonts))
    stamp_group,stamp=capture("Approved stamp stage",lambda:desk(args.assets,fonts))
    storage,boards=capture("Bonded-storage inventory",lambda:storage_cards(args.assets))
    grains,motes=capture("Sparse suspended dust",particulate)
    gov,government=capture("Government office",lambda:office(args.assets,fonts))
    dusk,road_lights=capture("Coastal road set",lambda:coast(args.assets))
    actor_mats=(
        grain(surface("Matte slate work jacket",(.008,.011,.016),.81,
                      **{"Sheen Weight":.07,"Specular IOR Level":.17}),190,.24,.002),
        surface("Neutral shirt baffle",(.019,.024,.033),.73),
        surface("Warm matte silhouette",(.031,.020,.013),.74,**{"Specular IOR Level":.19}),
        surface("Dark service boots",(.021,.020,.019),.55),
    )
    silhouette_group,silhouette=capture("Approved inspection officer",lambda:officer(actor_mats))
    lamps_group,lamps=capture("Headlight pools",lambda:[
        area("959 headlight beam",(x,-1.90,.59),(x*1.4,-7,.17),190,
             (1,.87,.71),.12,.15,49) for x in (-.63,.63)])
    root=vehicle_asset[1]
    for lamp in lamps:
        keep_transform(lamp,root)
    bulb=bpy.data.materials["Dim incandescent filament"].node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
    headlamp=bpy.data.materials["Headlamp lens and fluting"].node_tree.nodes.get("Principled BSDF")
    headlamp.inputs["Emission Color"].default_value=(.77,.73,.60,1)
    lens_light=headlamp.inputs["Emission Strength"]
    red=bpy.data.materials["Moulded red lens"].node_tree.nodes.get("Principled BSDF")
    red.inputs["Emission Color"].default_value=(.21,.008,.004,1)
    lens_glow=red.inputs["Emission Strength"]
    dust=dust_coat(vehicle_asset[-1])
    cams={name:camera(name,m,f) for name,m,f in (
        ("blocked",51,3.6),("stamp",66,8.3),("headlight",78,5.6),("wheel",66,5.6),
        ("rear",46,4.0),("record",66,8.3),("storage",46,3.55),("calendar",57,5.6),
        ("office",55,3.5),("draft",78,7.1),("signature",71,7.1),("rule",64,6.3),
        ("gate",54,4.0),("ignition",71,5.0),("road_front",49,4.3),
        ("road_side",61,5.0),("road_rear",50,4.3))}
    groups={"car":vehicle_asset[0],"bay":bay,"haze":capture_haze,"barrier":gate_group,"desk":stamp_group,
            "boards":storage,"dust":grains,"gov":gov,"dusk":dusk,"officer":silhouette_group,
            "lamps":lamps_group}
    light_power={obj:obj.data.energy for obj in bay.objects if obj.type=="LIGHT"}
    light_colors={obj:obj.data.color[:] for obj in light_power}
    return scene,groups,(vehicle_asset,hinge,stamp,boards,motes,government,road_lights,
                        silhouette,bulb,lens_light,lens_glow,dust,cams,light_power,light_colors,night,twilight)


def tracking(camera, eye, target, focus):
    camera.location=eye
    aim(camera,target)
    camera.data.dof.focus_distance=max(.08,(Vector(focus)-camera.location).length)


def transforms(state,frame,shots):
    scene,groups,props=state
    (asset,hinge,stamp,boards,motes,government,road_lights,actor,
     bulb,lens_light,tail,dust,cameras,lights,colours,night,twilight)=props
    _,root,body,hubs,wheels,_=asset
    time=(frame-1)/FPS
    index=bisect_right([t for t,_ in shots],time)-1
    mark,name=shots[index]
    finish=shots[index+1][0] if index+1<len(shots) else DURATION
    progress=min(1.,(time-mark)/(finish-mark))
    scene.frame_set(frame)
    cam=cameras[name]
    scene.camera=cam
    scene.render.use_motion_blur=False
    in_road=name.startswith("road_")
    scene.world=twilight if in_road else night
    in_office=name in ("office","draft","signature","rule")
    car_visible=name not in ("stamp","record","office","draft","signature","rule")
    visible=set()
    if in_road:
        visible.update(("dusk","lamps"))
    elif in_office:
        visible.add("gov")
    elif name in ("stamp","record"):
        visible.add("desk")
    else:
        visible.update(("bay","haze"))
    if car_visible:
        visible.add("car")
    if name in ("blocked","gate","ignition"):
        visible.add("barrier")
    if name in ("blocked","storage"):
        visible.add("officer")
    if name in ("storage","calendar"):
        visible.add("dust")
    if name=="calendar":
        visible.add("boards")
    if name=="ignition" and progress>.42:
        visible.add("lamps")
    for group_name,g in groups.items():
        g.hide_render=group_name not in visible

    storage=name in ("storage","calendar")
    flicker=.69+.25*math.cos((time-7)*3.1)+.09*math.sin((time-7)*8.2)
    for obj,energy in lights.items():
        obj.data.energy=energy*(flicker if storage else 1.)
        obj.data.color=colours[obj] if not storage else tuple(c*(.97,.97,1.)[i] for i,c in enumerate(colours[obj]))
    dust.default_value=(.26+.34*ease(7.05,10.2,time)) if storage else 0.
    for j,mote in enumerate(motes):
        mote.delta_location=(.022*math.sin(time+j),.013*math.cos(time*1.6+j),.017*math.sin(time*.75+j))
    root.location=(0,0,0)
    root.rotation_euler=(0,0,0)
    body.location=(0,0,0)
    body.rotation_euler=(0,0,0)
    bulb.default_value=1.85
    lens_light.default_value=0.
    tail.default_value=.0
    for key,w in wheels.items():
        w.rotation_euler.x=0
        hubs[key].delta_location.z=0
        hubs[key].rotation_euler.z=0

    if name=="blocked":
        shift=1.34*(1-ease(-.13,1.44,time))+.18
        root.location.y=shift
        for w in wheels.values():
            w.rotation_euler.x=(1.52-shift)/.312
        hinge.rotation_euler.y=1.37*(1-ease(.21,.83,time))
        if .83<=time<=1.15:
            hinge.rotation_euler.y+=.035*math.sin((time-.83)*40)*math.exp(-13*(time-.83))
        officer_at(actor,frame)
        tracking(cam,(1.27-.40*progress,-5.96+.27*progress,1.01),
                 (0,-.69+shift*.26,.84),(.12,-1.57+shift,.70))
    elif name in ("stamp","record"):
        stamp_root,paper,fresh,rejected=stamp
        hit=ease(0,.40,progress)
        lift=ease(.47,.91,progress)
        if name=="record":
            hit=lift=1.
        stamp_root.location=(7.07-.046*hit+.105*lift,.045-.123*hit+.151*lift,
                             .941+.33*(1-hit)+.25*lift)
        stamp_root.rotation_euler=(.15*(1-hit)-.17*lift,.08*(1-hit),-.08)
        paper.data.materials[0]=rejected if hit>=.999 else fresh
        tracking(cam,(7.08+.024*progress,-.26+.038*progress,1.58-.029*progress),
                 (7.,-.003,.944),(7.018,-.045,.942))
    elif name=="headlight":
        tracking(cam,(1.32-.30*progress,-2.97-.28*progress,.72+.035*progress),
                 (.59,-1.69,.594),(.622,-1.83,.608))
    elif name=="wheel":
        tracking(cam,(2.10+.20*progress,-1.99+.60*progress,.49-.03*progress),
                 (.77,-1.20,.326),(.865,-1.195,.315))
    elif name=="rear":
        tracking(cam,(2.52+.27*progress,4.12-.70*progress,1.09+.10*progress),
                 (.045,.65,.707),(.19,1.37,.74))
    elif name=="storage":
        officer_at(actor,147)
        tracking(cam,(1.74+.36*progress,-5.16+.50*progress,1.43),
                 (-.03,-.09,.84),(.14,-.83,.74))
    elif name=="calendar":
        board,pages=boards
        steps=min(3,int(progress*4))
        board.data.materials[0]=pages[steps]
        board.rotation_euler.z=.07*math.sin((progress*4)%1*math.tau)*.33
        tracking(cam,(1.37-.22*progress,-3.97+.28*progress,1.23),
                 (.12,-1.44,.78),(.73,-2.39,.75))
    elif in_office:
        paper,version,signed,pen,(p1,p2)=government
        officer_at(p1,1)
        officer_at(p2,1)
        p1[0].location=(-.67,.79,0)
        p1[0].rotation_euler.z=.1+.1*progress
        p2[0].location=(1.03,1.30,0)
        p2[0].rotation_euler.z=-.39-.1*progress
        pen.hide_render=name not in ("signature",)
        for child in pen.children:
            child.hide_render=pen.hide_render
        paper.data.materials[0]=signed if name=="rule" or (name=="signature" and progress>.66) else version
        pen.location=(-.016+.168*ease(.09,.68,progress),-.132+.012*math.sin(progress*15),
                      .988+.087*(1-ease(0,.22,progress))+.12*ease(.67,1.,progress))
        if name=="office":
            tracking(cam,(.79-.39*progress,-3.33+.35*progress,1.49),
                     (.01,.55,1.27),(.13,.03,1.12))
        elif name=="draft":
            tracking(cam,(-.53+.24*progress,-.56+.19*progress,1.64),
                     (.08,.01,.98),(.12,-.019,.99))
        elif name=="signature":
            tracking(cam,(.218+.017*progress,-.285,1.63-.041*progress),
                     (.098,-.055,.987),(.097,-.10,.987))
        else:
            tracking(cam,(.34-.12*progress,-.51+.13*progress,1.56),
                     (.095,-.014,.988),(.082,-.02,.987))
    elif name=="gate":
        hinge.rotation_euler.y=1.37*ease(.11,.93,progress)
        tracking(cam,(.68-.29*progress,-6.09+.29*progress,1.19),
                 (-.02,-1.02,.91),(.08,-1.70,.61))
    elif name=="ignition":
        hinge.rotation_euler.y=1.37
        bulb.default_value=1.85+66*ease(.41,.50,progress)
        lens_light.default_value=3.2*ease(.41,.55,progress)
        root.location.y=-.70*ease(.72,1,progress)
        for w in wheels.values():
            w.rotation_euler.x=-root.location.y/.312
        tracking(cam,(1.13-.10*progress,-3.38-.46*progress,.72),
                 (.39,-1.66+root.location.y,.63),(.63,-1.80+root.location.y,.59))
    elif in_road:
        road_t=time-19.30
        distance=16.5*road_t+1.48*road_t**2
        lateral=-.82+.21*math.sin(road_t*1.56)
        root.location=(lateral,-2.5-distance,0)
        root.rotation_euler.z=.017*math.cos(road_t*1.56)
        body.location.z=.013+.010*math.sin(distance*.76)
        body.rotation_euler.x=.0051*math.sin(distance*.82)
        body.rotation_euler.y=.0048*math.sin(road_t*1.8)
        for k,w in wheels.items():
            w.rotation_euler.x=distance/.312
            hubs[k].delta_location.z=.0041*math.sin(distance*1.07+(.9 if k[1]=="L" else 0))
            hubs[k].rotation_euler.z=root.rotation_euler.z*.42 if k[0]=="F" else 0
        bulb.default_value=56
        lens_light.default_value=1.90
        tail.default_value=.60
        x,y,_=root.location
        for light in road_lights:
            light.location.y=y-3.1
            aim(light,(x,y-.48,.63))
        if name=="road_front":
            tracking(cam,(x+3.20-.40*progress,y-5.48+.52*progress,1.15-.16*progress),
                     (x+.08,y-.41,.70),(x+.47,y-.85,.59))
        elif name=="road_side":
            tracking(cam,(x+3.48+.18*progress,y-1.79+2.32*progress,.75+.13*progress),
                     (x,y-.04,.64),(x+.73,y-.14,.51))
        else:
            tracking(cam,(x+2.51-.54*progress,y+4.24+1.34*progress,1.00+.35*progress),
                     (x-.07,y+.18,.69),(x+.15,y+1.17,.68))


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--assets",type=Path,required=True)
    p.add_argument("--timing",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--scale",type=int,default=100)
    p.add_argument("--samples",type=int,default=8)
    p.add_argument("--frames",type=int,nargs="+")
    p.add_argument("--start",type=int,default=1)
    p.add_argument("--end",type=int,default=END)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    a.assets=a.assets.resolve()
    a.out=a.out.resolve()
    a.out.mkdir(exist_ok=True,parents=True)
    cuts=planned(json.loads(a.timing.read_text()))
    state=setup(a)
    for frame in a.frames or range(a.start,a.end+1):
        started=time.monotonic()
        transforms(state,frame,cuts)
        scene=state[0]
        scene.render.filepath=str(a.out/f"{frame:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"YUB FRAME {frame:03d} {time.monotonic()-started:.3f}s",flush=True)


if __name__=="__main__":
    main()
