"""Reusable illustrative proving-ground straight, in metres, travel along negative Y."""
import math
import random
import bpy
from assets.materials.yub_cinematic import box, grain, surface, pipe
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
