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

ENV_SPEC=importlib.util.spec_from_file_location('track',ROOT/'assets/environments/automotive-test-track/stage_revb.py')
environment=importlib.util.module_from_spec(ENV_SPEC)
ENV_SPEC.loader.exec_module(environment)

FPS=30
FRAMES=624
SHOTS=[
    (0,24,'pass'), (24,60,'tracking'), (60,102,'limiter'),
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
    bpy.context.view_layer.update()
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
        for side,x in [('L',.21),('R',-.21)]:
            for bone_name,point,pole in [
                ('hand_'+side,(x,-.75,.83),(x*2,-.4,.65)),
                ('foot_'+side,(x*.65,-1.0,.2),(x,-.8,.49)),
            ]:
                target=empty(name+' '+bone_name+' target',point,anchor)
                pole_obj=empty(name+' '+bone_name+' pole',pole,anchor)
                con=rig.pose.bones[bone_name].constraints.new('IK')
                con.target=target
                con.pole_target=pole_obj
                con.chain_count=3
                con.use_stretch=False
        for side in ('L','R'):
            for finger in ('index','middle','ring','pinky','thumb'):
                for joint in (1,2,3):
                    bone=rig.pose.bones[f'{finger}_{joint:02d}_{side}']
                    bone.rotation_mode='XYZ'
                    bone.rotation_euler.x=-.35 if finger=='thumb' else (-.45 if joint==1 else -.85)
        anchor.scale=(.92,.92,.92)
    return rig,anchor



def build(args,kind,start=0):
    bpy.ops.wm.open_mainfile(filepath=str(args.master.resolve()))
    configure()
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=args.samples
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=6
    scene.cycles.adaptive_threshold=.035
    scene.cycles.use_light_tree=True
    scene.cycles.transmission_bounces=4
    scene.render.use_persistent_data=True
    scene.render.resolution_x=args.width
    scene.render.resolution_y=round(args.width*16/9)
    scene.render.resolution_percentage=100
    scene.render.fps=FPS
    scene.render.use_motion_blur=True
    scene.render.motion_blur_shutter=.38 if kind=='pass' else .48
    scene.render.image_settings.color_mode='RGB'
    colour_grade(scene)
    scene.view_settings.exposure=-.25
    scene.view_settings.look='AgX - Medium High Contrast'
    root=bpy.data.objects['F1 | Placement']
    body=bpy.data.objects['F1 | Sprung body']
    needle=None
    rigs=[]
    if kind in ('limiter','rpm'):
        needle=instrument()
    elif kind in ('workshop','decision'):
        rigs=environment.workshop(args.crew,crew)
        root['engine_cover']=1.
        root.update_tag()
    else:
        before_track=set(scene.objects)
        environment.build(650)
        t0=start/FPS
        offset=-(65*t0+1.15*t0*t0)+50
        for obj in set(scene.objects)-before_track:
            obj.location.y+=offset
        sky=scene.world.node_tree.nodes.new('ShaderNodeTexSky')
        sky.sky_type='NISHITA'
        sky.sun_elevation=math.radians(30)
        sky.air_density=1.15
        sky.dust_density=1.4
        sky.sun_rotation=math.radians(35)
        bg=scene.world.node_tree.nodes.get('Background')
        scene.world.node_tree.links.new(sky.outputs[0],bg.inputs[0])
        bg.inputs[1].default_value=.30
        fill=area('Broad sky reflection',(-4,-2,7),(0,0,.7),380,(.82,.9,1),10,9)
        fill.parent=root
        rim=area('Warm side reflection',(5,2,4),(0,0,.6),260,(1,.89,.73),7,4)
        rim.parent=root
        scene.view_layers[0].use_pass_mist=True
        scene.world.mist_settings.start=35
        scene.world.mist_settings.depth=500
        scene.world.mist_settings.falloff='LINEAR'
        scene.use_nodes=True
        nodes=scene.node_tree.nodes;nodes.clear()
        layer=nodes.new('CompositorNodeRLayers')
        factor=nodes.new('CompositorNodeMath');factor.operation='MULTIPLY';factor.inputs[1].default_value=.40
        blend=nodes.new('CompositorNodeMixRGB');blend.inputs[2].default_value=(.48,.57,.65,1)
        output=nodes.new('CompositorNodeComposite')
        scene.node_tree.links.new(layer.outputs['Mist'],factor.inputs[0])
        scene.node_tree.links.new(factor.outputs[0],blend.inputs[0])
        scene.node_tree.links.new(layer.outputs['Image'],blend.inputs[1])
        scene.node_tree.links.new(blend.outputs[0],output.inputs[0])
        driver,anchor=crew(args.crew,'Helmeted central driver',(0,.03 if kind=='shift' else .35,0),root,True)
        rigs=[driver]
        environment.restyle_driver(driver)
        if kind=='shift':
            for side,x in [('L',.21),('R',-.21)]:
                bpy.data.objects['Helmeted central driver hand_'+side+' target'].location=(x,-.49,.79)
        cabin=area('Driver cabin fill',(.3,.12,1.02),(0,.35,.78),12,(.9,.95,1),.60,.50)
        cabin.parent=root
    view=camera('XP5 '+kind,40,6.3)
    view.data.dof.use_dof=False
    scene.camera=view
    if kind=='pov':
        view.data.sensor_fit='VERTICAL'
        view.data.sensor_height=24
    return scene,root,body,view,needle,rigs


def animate(args,kind,start,stop):
    scene,root,body,view,needle,rigs=build(args,kind,start)
    if False:  # Engineers stay at their equipment; no sliding walk cycle.
        walker=rigs[1]
        walker.animation_data.action=None
        walk_action=next(a for a in bpy.data.actions if a.name.startswith('walk_skeleton'))
        track=walker.animation_data.nla_tracks.new()
        strip=track.strips.new('Purposeful approach to equipment',start,walk_action)
        strip.repeat=2
        strip.frame_end=stop
    for f in range(start-2,stop+3):
        t=f/FPS
        local=(f-start)/FPS
        base=65*(start/FPS)+1.15*(start/FPS)**2
        shot_speed={'pass':75,'driver':75,'tracking':77,'shift':80,'wheel':85,'pursuit':87,'speed200':89.408,'pov':98.3488,'speed240':107.2896,'record':107.3343,'hero':107.3343}.get(kind,75)
        distance=base+shot_speed*local+.075*local*local
        y=-distance
        root.location=(0,y,-.012)
        if kind in ('workshop','decision','limiter','rpm'):
            root.location=(0,0,-.012)
        root.keyframe_insert('location',frame=f)
        body.location.z=.0015*math.sin(t*15)
        body.rotation_euler.x=.0006*math.sin(t*9)
        body.keyframe_insert('location',frame=f)
        body.keyframe_insert('rotation_euler',frame=f)
        for corner in ('FL','FR'):
            steer=bpy.data.objects['F1 | '+corner+' steer Z']
            steer.rotation_euler.z=.00005*math.sin(t*1.2)
            if kind in ('workshop','decision'):
                steer.rotation_euler.z=0
            steer.keyframe_insert('rotation_euler',frame=f)
        for corner,radius in [('FL',.32594),('FR',.32594),('RL',.3769),('RR',.3769)]:
            wheel=bpy.data.objects['F1 | '+corner+' roll X']
            wheel.rotation_euler.x=distance/radius
            if kind in ('workshop','decision'):
                wheel.rotation_euler.x=0
            wheel.keyframe_insert('rotation_euler',frame=f)
        if kind=='shift':
            hand=bpy.data.objects['Helmeted central driver hand_R target']
            reach=math.sin(math.pi*min(max(local/1.2,0),1))**2
            # Fit the curled finger centre to the visible existing gear knob (-.25, -.50, .52).
            hand.location=Vector((-.21,-.49,.79)).lerp(Vector((-.29836,-.48104,.58097)),reach)
            hand.keyframe_insert('location',frame=f)
        if kind in ('workshop','decision'):
            environment.animate_engineers(rigs,local,f)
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
            # Three genuinely different native-motion opening tests.
            if args.opening_variant==1:
                eye=(2.7,-4.6-shot_speed*local*.83,.38)
                target=(0,y+.1,.57)
                lens=35
            elif args.opening_variant==2:
                eye=(2.65,y-4.9,.38)
                target=(0,y,.62)
                lens=32
            else:
                eye=(-2.8,y+5.0,.62)
                target=(0,y+.1,.65)
                lens=35
        elif kind in ('limiter','rpm'):
            rpm=7000+min(max(local/(stop-start)*FPS,0),1)*(500 if kind=='limiter' else 1300)
            needle.rotation_euler.z=math.radians(225-rpm/1000*30)
            needle.keyframe_insert('rotation_euler',frame=f)
            eye=(.015+local*.005,-.035,10.64)
            target=(0,0,10.02)
            lens=46
        elif kind=='workshop':
            eye=(-4.8,5.9,1.65)
            target=(.1,.85,1.0)
            lens=34
        elif kind=='decision':
            eye=(4.15,-.15,1.16)
            target=(3.14,.99,1.03)
            lens=42
        elif kind in ('driver','shift'):
            eye=(.52,y+.05,.99)
            target=(0,y+.35,.99)
            lens=55
            if kind=='shift':
                eye=(-.62,y+.17,.96)
                target=(-.20,y-.25,.72)
                lens=32
        elif kind=='wheel':
            eye=(1.65,y-1.75,.42)
            target=(.8,y-1.15,.33)
            lens=40
        elif kind=='pov':
            eye=(0,y+.16,.96)
            target=(0,y-50,.9)
            lens=28
        elif kind in ('pursuit','record'):
            eye=(-2.6,y+5.6,1.05)
            target=(0,y+.3,.57)
            lens=42
        elif kind=='speed200':
            eye=(-3.1,-(base+shot_speed*.45),.65)
            target=(0,y,.61)
            lens=34
        elif kind=='speed240':
            eye=(2.5,y-4.5,.55)
            target=(0,y-.15,.58)
            lens=37
        elif kind=='hero':
            # Final tracking beat becomes a real retreating flyby after the last word.
            release=max(0,local-2.15)
            eye=(3.1,y-5.4+release*55,.52)
            target=(0,y+.1,.63)
            lens=35
        else:
            eye=(2.8,y-5.1,.43)
            target=(0,y,.64)
            lens=33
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
    parser.add_argument('--samples',type=int,default=48)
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
