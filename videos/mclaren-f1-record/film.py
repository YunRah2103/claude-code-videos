"""YUB 007 cinematic reconstruction, native 30 FPS Blender picture renderer."""
import argparse
import importlib.util
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'assets/vehicles/mclaren-f1'))
from xp5 import configure
from assets.materials.yub_cinematic import aim, area, box, grain, pipe, surface
from assets.lighting.yub_cinematic import camera, colour_grade

FPS=30
FRAMES=624
SHOTS=[
    (0,24,'pass'), (24,60,'limiter'), (60,102,'driver'),
    (102,147,'tracking'), (147,192,'workshop'), (192,234,'decision'),
    (234,270,'shift'), (270,303,'wheel'), (303,339,'pursuit'),
    (339,390,'rpm'), (390,418,'speed200'), (418,446,'pov'),
    (446,474,'speed240'), (474,528,'record'), (528,624,'hero'),
]


def empty(name,location=(0,0,0),parent=None):
    o=bpy.data.objects.new(name,None)
    bpy.context.collection.objects.link(o)
    o.location=location
    o.parent=parent
    return o


def text(name,words,location,size,material,rotation=(0,0,0),align='CENTER'):
    data=bpy.data.curves.new(name,'FONT')
    data.body=words
    data.align_x=align
    data.size=size
    data.extrude=.0003
    o=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(o)
    o.location=location
    o.rotation_euler=rotation
    data.materials.append(material)
    return o


def cylinder(name,location,radius,depth,material):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=radius,depth=depth,location=location)
    o=bpy.context.object
    o.name=name
    o.data.materials.append(material)
    return o


def instrument():
    black=surface('Instrument | matte dial',(.007,.009,.01),.48)
    leather=grain(surface('Instrument | leather binnacle',(.018,.021,.022),.52),230,.18,.0004)
    white=surface('Instrument | ivory ink',(.85,.83,.72),.5)
    red=surface('Instrument | red needle',(.75,.025,.012),.31)
    metal=surface('Instrument | brushed bezel',(.22,.24,.25),.27,.9)
    box('Macro dashboard',(0,0,9.94),(.9,.5,.09),leather,.03)
    cylinder('Tach bezel',(0,0,10),.187,.025,metal)
    cylinder('Tach face',(0,0,10.016),.174,.009,black)
    for i in range(46):
        theta=math.radians(225-i*6)
        r=.151 if i%5 else .143
        tick=box('Dial graduation',(r*math.cos(theta),r*math.sin(theta),10.024),(.014 if i%5 else .025,.0018,.001),red if i>=38 else white)
        tick.rotation_euler.z=theta
    for i in range(10):
        theta=math.radians(225-i*30)
        text('Dial numeral',str(i),(.119*math.cos(theta),.119*math.sin(theta)-.008,10.026),.022,white)
    text('Dial legend','RPM x 1000',(0,-.067,10.026),.011,white)
    needle=empty('Tach needle pivot',(0,0,10.03))
    blade=box('Tach needle',(.061,0,10.032),(.139,.0035,.0025),red)
    world=blade.matrix_world.copy()
    blade.parent=needle
    blade.matrix_world=world
    cylinder('Needle hub',(0,0,10.036),.012,.006,metal)
    area('Instrument softbox',(.1,-.3,10.8),(0,0,10),8,(1,.86,.65),.7,.4)
    return needle


def crew(path,name,location,parent=None,seated=False):
    before=set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    imported=set(bpy.context.scene.objects)-before
    for o in list(imported):
        if o.name.startswith('Icosphere'):
            bpy.data.objects.remove(o,do_unlink=True)
            imported.remove(o)
    rig=next(o for o in imported if o.type=='ARMATURE')
    rig.name=name
    anchor=empty(name+' placement',location,parent)
    for o in imported:
        if o.parent not in imported:
            o.parent=anchor
    rig.animation_data_clear()
    if not seated:
        rig.animation_data_create()
        rig.animation_data.action=next(a for a in bpy.data.actions if a.name.startswith('idle_skeleton')).copy()
    if seated:
        # Lower the pelvis into the central seat. IK targets hold hands and feet on controls.
        hips=rig.pose.bones['hips']
        hips.location=rig.data.bones['hips'].matrix_local.to_3x3().inverted()@Vector((0,0,-.57))
        for side,x in [('L',-.21),('R',.21)]:
            for bone_name,point,pole in [
                ('hand_'+side,(x,-1.0,.83),(x*2,-.4,.65)),
                ('foot_'+side,(x*.65,-1.38,.2),(x,-.8,.49)),
            ]:
                target=empty(name+' '+bone_name+' target',point,anchor)
                pole_obj=empty(name+' '+bone_name+' pole',pole,anchor)
                con=rig.pose.bones[bone_name].constraints.new('IK')
                con.target=target
                con.pole_target=pole_obj
                con.chain_count=3
        anchor.scale=(.92,.92,.92)
    return rig,anchor


def workshop(path):
    floor=grain(surface('Workshop | concrete',(.18,.19,.18),.78),6,.18,.006)
    wall=surface('Workshop | painted wall',(.42,.44,.41),.8)
    metal=surface('Workshop | steel',(.09,.12,.13),.31,.75)
    rubber=surface('Workshop | rubber',(.016,.019,.02),.6)
    box('Engineering bay floor',(0,0,-.12),(17,23,.2),floor)
    box('Workshop back wall',(0,-6,2.5),(17,.2,5),wall)
    box('Workshop side wall',(-7,0,2.5),(.2,12,5),wall)
    for x in (-5,-2,2,5):
        box('Workshop pillar',(x,-5.8,2.5),(.22,.4,5),metal)
        area('Workshop overhead strip',(x,0,4.5),(0,0,0),350,(.84,.91,1),.65,5)
    box('Work bench',(3.2,1,.91),(1.8,.8,.09),metal,.025)
    for x in (2.5,3.9):
        for y in (.7,1.3):
            box('Bench leg',(x,y,.44),(.07,.07,.88),metal)
    box('Period laptop base',(3.15,.94,.98),(.34,.25,.025),rubber,.009)
    display=box('Laptop display',(3.15,1.06,1.11),(.34,.015,.24),rubber,.009,rotation=(math.radians(-12),0,0))
    screen=surface('Workshop | monochrome display',(.03,.13,.08),.45,**{'Emission Color':(.03,.13,.08,1),'Emission Strength':.6})
    box('Laptop illuminated panel',(3.15,1.045,1.11),(.3,.003,.19),screen,rotation=(math.radians(-12),0,0))
    for i in range(4):
        box('Diagnostic equipment',(3.8,3.1+i*.48,.35),(.5,.35,.7),metal,.015)
    for x in (-5,-3,0,3,5):
        box('Workshop glazed panel',(x,-5.86,2.55),(1.65,.025,1.7),metal,.01)
        box('Workshop light panel',(x,-5.83,2.55),(1.5,.01,1.55),wall)
        box('Equipment cabinet',(x,-4.9,.6),(1.2,.7,1.2),metal,.025)
    rigs=[]
    for name,loc,angle in [('Engineer inspecting engine',(-1.45,1.7,0),-.7),('Engineer at equipment',(3.05,.2,0),math.pi)]:
        rig,anchor=crew(path,name,loc)
        anchor.rotation_euler.z=angle
        rigs.append(rig)
    return rigs


def build(args,kind,start=0):
    bpy.ops.wm.open_mainfile(filepath=str(args.master.resolve()))
    configure()
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=args.samples
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=6
    scene.cycles.transmission_bounces=4
    scene.render.use_persistent_data=True
    scene.render.resolution_x=args.width
    scene.render.resolution_y=round(args.width*16/9)
    scene.render.resolution_percentage=100
    scene.render.fps=FPS
    scene.render.use_motion_blur=True
    scene.render.motion_blur_shutter=.42
    scene.render.image_settings.color_mode='RGB'
    colour_grade(scene)
    scene.view_settings.exposure=-.35
    root=bpy.data.objects['F1 | Placement']
    body=bpy.data.objects['F1 | Sprung body']
    needle=None
    rigs=[]
    if kind in ('limiter','rpm'):
        needle=instrument()
    elif kind in ('workshop','decision'):
        rigs=workshop(args.crew)
        root['engine_cover']=1.
        root.update_tag()
    else:
        spec=importlib.util.spec_from_file_location('track',ROOT/'assets/environments/automotive-test-track/stage.py')
        track=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(track)
        before_track=set(scene.objects)
        track.build(500)
        t0=start/FPS
        offset=-(65*t0+1.15*t0*t0)+50
        for obj in set(scene.objects)-before_track:
            obj.location.y+=offset
        sky=scene.world.node_tree.nodes.new('ShaderNodeTexSky')
        sky.sky_type='NISHITA'
        sky.sun_elevation=math.radians(18)
        sky.sun_rotation=math.radians(130)
        bg=scene.world.node_tree.nodes.get('Background')
        scene.world.node_tree.links.new(sky.outputs[0],bg.inputs[0])
        bg.inputs[1].default_value=.24
        driver,anchor=crew(args.crew,'Helmeted central driver',(0,.35,0),root,True)
        rigs=[driver]
        cabin=area('Driver cabin fill',(0,-.4,1.4),(0,.25,.75),55,(.9,.95,1),.6,.4)
        cabin.parent=root
    view=camera('XP5 '+kind,40,6.3)
    view.data.dof.use_dof=False
    scene.camera=view
    return scene,root,body,view,needle,rigs


def animate(args,kind,start,stop):
    scene,root,body,view,needle,rigs=build(args,kind,start)
    for f in range(start-2,stop+3):
        t=f/FPS
        local=(f-start)/FPS
        distance=65*t+1.15*t*t
        y=-distance
        speed=65+2.3*t
        root.location=(0,y,-.012)
        if kind in ('workshop','decision','limiter','rpm'):
            root.location=(0,0,-.012)
        root.keyframe_insert('location',frame=f)
        body.location.z=.0015*math.sin(t*15)
        body.rotation_euler.x=.0006*math.sin(t*9)
        body.keyframe_insert('location',frame=f)
        body.keyframe_insert('rotation_euler',frame=f)
        for corner,radius in [('FL',.32594),('FR',.32594),('RL',.3769),('RR',.3769)]:
            wheel=bpy.data.objects['F1 | '+corner+' roll X']
            wheel.rotation_euler.x=distance/radius
            if kind in ('workshop','decision'):
                wheel.rotation_euler.x=0
            wheel.keyframe_insert('rotation_euler',frame=f)
        if kind=='shift':
            hand=bpy.data.objects['Helmeted central driver hand_R target']
            reach=math.sin(math.pi*min(max(local/1.2,0),1))**2
            hand.location=(.21+.13*reach,-1+.48*reach,.83-.23*reach)
            hand.keyframe_insert('location',frame=f)
        for rig in rigs:
            for name,axis,angle in [('head',2,.025*math.sin(t*2)),('spine1',0,.012*math.sin(t*3))]:
                bone=rig.pose.bones[name]
                bone.rotation_mode='XYZ'
                bone.rotation_euler[axis]=angle
                bone.keyframe_insert('rotation_euler',frame=f)
            if kind in ('workshop','decision'):
                arm=rig.pose.bones['upperarm_R']
                arm.rotation_mode='XYZ'
                arm.rotation_euler.x=.55+.15*math.sin(local*2.5)
                arm.keyframe_insert('rotation_euler',frame=f)
        if kind=='pass':
            eye=(3,-9,.55)
            target=(0,y,.65)
            lens=32
            if args.opening_variant==2:
                eye=(2.6,y-4.6,.55)
            elif args.opening_variant==3:
                eye=(-2.8,y+5.2,.85)
        elif kind in ('limiter','rpm'):
            rpm=7000+min(max(local/(stop-start)*FPS,0),1)*(500 if kind=='limiter' else 1300)
            needle.rotation_euler.z=math.radians(225-rpm/1000*30)
            needle.keyframe_insert('rotation_euler',frame=f)
            eye=(.015+local*.005,-.035,10.64)
            target=(0,0,10.02)
            lens=46
        elif kind=='workshop':
            eye=(-3.7,4.4,1.65)
            target=(-.1,1.3,.78)
            lens=36
        elif kind=='decision':
            eye=(4.2,-1.2,1.48)
            target=(2.85,.85,1.05)
            lens=37
        elif kind in ('driver','shift'):
            eye=(.34,y-.02,.96)
            target=(0,y+.35,.96)
            lens=36
        elif kind=='wheel':
            eye=(1.65,y-1.75,.42)
            target=(.8,y-1.15,.33)
            lens=40
        elif kind=='pov':
            eye=(0,y+.05,1.03)
            target=(0,y-50,.95)
            lens=24
        elif kind in ('pursuit','record'):
            eye=(-2.6,y+5.6,1.05)
            target=(0,y+.3,.57)
            lens=42
        elif kind=='speed200':
            eye=(-3.1,-(65*13.45+1.15*13.45**2),.65)
            target=(0,y,.61)
            lens=34
        elif kind=='speed240':
            eye=(2.5,y-4.5,.55)
            target=(0,y-.15,.58)
            lens=37
        elif kind=='hero':
            eye=(3.3-local*.2,y-5.2,.85+local*.05)
            target=(0,y,.64)
            lens=39
        else:
            eye=(3.1,y-4.8,.64)
            target=(0,y,.61)
            lens=36
        view.location=eye
        aim(view,target)
        view.data.lens=lens
        view.keyframe_insert('location',frame=f)
        view.keyframe_insert('rotation_euler',frame=f)
    for obj in scene.objects:
        if obj.animation_data and obj.animation_data.action:
            for curve in obj.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation='LINEAR'
    return scene


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--master',type=Path,default=Path('out/mclaren-f1-private.blend'))
    parser.add_argument('--crew',type=Path,default=Path('out/characters/pit-crew-textured.glb'))
    parser.add_argument('--shot',type=int,required=True)
    parser.add_argument('--opening-variant',type=int,choices=[1,2,3],default=1)
    parser.add_argument('--first',type=int)
    parser.add_argument('--last',type=int)
    parser.add_argument('--width',type=int,default=1080)
    parser.add_argument('--samples',type=int,default=24)
    parser.add_argument('--out',type=Path,default=Path('out/frames'))
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    start,stop,kind=SHOTS[args.shot]
    scene=animate(args,kind,start,stop)
    args.out.mkdir(parents=True,exist_ok=True)
    for frame in range(args.first if args.first is not None else start,args.last if args.last is not None else stop):
        scene.frame_set(frame)
        scene.render.filepath=str(args.out.resolve()/f'{frame:04d}.png')
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    main()
