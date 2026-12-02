"""Reusable illustrative proving-ground straight, in metres, travel along negative Y."""
import math
import random
import bpy
from mathutils import Vector
from assets.materials.yub_cinematic import box, grain, surface, pipe, area
from assets.environments.coastal_road.stage import pine_grove


def build(length=2400):
    rng = random.Random(1998)
    asphalt = grain(surface('Track | fine asphalt', (.055,.062,.066),.83),180,.32,.002)
    concrete = grain(surface('Track | weathered concrete',(.31,.33,.32),.85),8,.2,.004)
    white = surface('Track | road paint',(.73,.74,.69),.75)
    grass = grain(surface('Track | verge',(.09,.13,.055),.96),3,.6,.06)
    bark = surface('Track | pine bark',(.075,.048,.027),.92)
    leaves = [surface('Track | foliage '+str(i),(.025+i*.008,.055+i*.01,.021+i*.004),.94) for i in range(4)]
    box('Continuous road',(0,-length/2, -.14),(13,length,.25),asphalt)
    box('Ground',(0,-length/2,-.25),(180,length,.2),grass)
    trees=[]
    for side in (-1,1):
        box('Edge line',(side*5.7,-length/2,.003),(.13,length,.006),white)
        for z in (.45,.73):
            box('Steel safety rail',(side*7,-length/2,z),(.11,length,.21),concrete)
        for y in range(20,-length,-12):
            box('Barrier support',(side*7,y,.43),(.15,.2,.84),concrete)
        for y in range(35,-length,-8):
            for row in range(3):
                x=side*(13+row*9+rng.uniform(-2,2))
                trees.append((x,y+rng.uniform(-3,3),0,rng.uniform(10,18)))
    prototype=pine_grove(leaves[1],[(0,0,0,12)])
    prototype.hide_render=True
    for x,y,z,height in trees:
        instance=bpy.data.objects.new('Forest evergreen',prototype.data)
        bpy.context.collection.objects.link(instance)
        instance.location=(x,y,z)
        instance.scale=(height/12,)*3
        instance.rotation_euler.z=rng.random()*math.tau
        pipe('Tree trunk',(x,y,0),(x,y,height*.75),.17,bark,vertices=6)
    for y in range(20,-length,-12):
        for x in (-2,2):
            box('Lane marking',(x,y,.004),(.12,4,.008),white)


def workshop(path,crew_factory):
    floor=grain(surface('Workshop | concrete',(.18,.19,.18),.78),6,.18,.006)
    wall=surface('Workshop | painted wall',(.42,.44,.41),.8)
    metal=surface('Workshop | steel',(.09,.12,.13),.31,.75)
    rubber=surface('Workshop | rubber',(.016,.019,.02),.6)
    box('Engineering bay floor',(0,0,-.12),(17,23,.2),floor)
    box('Workshop back wall',(0,-6,2.5),(17,.2,5),wall)
    box('Workshop side wall',(-7,0,2.5),(.2,23,5),wall)
    box('Workshop right wall',(7,0,2.5),(.2,23,5),wall)
    box('Workshop ceiling',(0,0,5),(14,23,.15),wall)
    for x in (-5,-2,2,5):
        box('Workshop pillar',(x,-5.8,2.5),(.22,.4,5),metal)
        area('Workshop overhead strip',(x,0,4.5),(0,0,0),350,(.84,.91,1),.65,5)
    box('Work bench',(3.2,1,.91),(1.8,.8,.09),metal,.025)
    for x in (2.5,3.9):
        for y in (.7,1.3):
            box('Bench leg',(x,y,.44),(.07,.07,.88),metal)
    box('Period laptop base',(3.15,.94,.98),(.34,.25,.025),rubber,.009)
    box('Laptop display',(3.15,1.06,1.11),(.34,.015,.24),rubber,.009,rotation=(math.radians(-12),0,0))
    screen=surface('Workshop | monochrome display',(.03,.13,.08),.45,**{'Emission Color':(.03,.13,.08,1),'Emission Strength':.6})
    box('Laptop illuminated panel',(3.15,1.045,1.11),(.3,.003,.19),screen,rotation=(math.radians(-12),0,0))
    for i in range(4):
        box('Diagnostic equipment',(3.8,3.1+i*.48,.35),(.5,.35,.7),metal,.015)
    for x in (-5,-3,0,3,5):
        box('Workshop glazed panel',(x,-5.86,2.55),(1.65,.025,1.7),metal,.01)
        box('Workshop light panel',(x,-5.83,2.55),(1.5,.01,1.55),wall)
        box('Equipment cabinet',(x,-4.9,.6),(1.2,.7,1.2),metal,.025)
    rigs=[]
    for name,loc,angle in [('Engineer inspecting engine',(-1.15,1.5,0),1.3),('Engineer at equipment',(3.05,.4,0),math.pi)]:
        rig,anchor=crew_factory(path,name,loc)
        anchor.rotation_euler.z=angle
        bpy.context.view_layer.update()
        points=[(-.65,1.45,1.12),(-.65,1.22,1.12)] if 'inspecting' in name else [(3.07,.84,1.05),(3.25,.84,1.05)]
        for side,point in zip(('L','R'),points):
            target=bpy.data.objects.new(name+' '+side+' control',None)
            bpy.context.collection.objects.link(target)
            target.parent=anchor
            target.location=anchor.matrix_world.inverted()@Vector(point)
            ik=rig.pose.bones['hand_'+side].constraints.new('IK')
            ik.target=target
            ik.chain_count=3
            ik.use_stretch=False
        rigs.append(rig)
    return rigs

