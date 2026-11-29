"""Dusk road set with measured lane markings, crash barriers and layered terrain."""

import math
import random

import bpy

from assets.materials.yub_cinematic import area, box, grain, mesh, photographic_material, quad, surface


def terrain(name,xs,ys,height,material):
    vertices=[(x,y,height(x,y)) for y in ys for x in xs]
    w=len(xs)
    faces=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i)
           for j in range(len(ys)-1) for i in range(w-1)]
    obj=mesh(name,vertices,faces,material)
    for face in obj.data.polygons:
        face.use_smooth=True
    return obj


def pine_grove(material, points):
    rng=random.Random(113)
    verts=[]
    faces=[]
    for px,py,pz,h in points:
        for layer in range(10):
            z=pz+h*(.25+layer*.069)
            reach=h*(.224-.020*layer)
            for branch in range(7):
                angle=math.tau*branch/7+layer*.73
                c,s=math.cos(angle),math.sin(angle)
                out=reach*rng.uniform(.72,1.13)
                for clump in range(3):
                    v=.28+.26*clump
                    cx,cy=px+c*out*v,py+s*out*v
                    level=z-.18*out*v+h*rng.uniform(-.021,.041)
                    radius=out*(.34-.07*clump)
                    for cluster in range(3):
                        start=len(verts)
                        points=[]
                        for m in range(5):
                            t=math.tau*m/5+cluster*.43+angle
                            r=radius*rng.uniform(.65,1.15)
                            points.append((cx+r*math.cos(t)*1.11,cy+r*math.sin(t),level+rng.uniform(-.08,.065)))
                        verts.extend(points)
                        verts.append((cx+.12*radius*c,cy+.07*radius*s,level+radius*.82))
                        for m in range(5):
                            faces.append((start+m,start+(m+1)%5,start+5))
    return mesh("Wind-shaped pines on the road cut",verts,faces,material)


def coast(assets):
    asphalt=photographic_material("Road aggregate | Poly Haven",assets,"asphalt_track",(5,115),
                                  (.70,.75,.84),.46)
    rock=grain(surface("Blue slate road cut",(.087,.085,.071),.76),3.8,.4,.11,
               (.033,.042,.048),(.135,.121,.090))
    hinter=grain(surface("Rocky distant headland",(.040,.064,.075),.90),.38,.24,.27,
                 (.048,.061,.068),(.110,.142,.146))
    dust=grain(surface("Compacted shoulder",(.13,.12,.095),.73),9,.48,.026,
               (.069,.064,.051),(.181,.157,.11))
    foliage=grain(surface("Pine needles",(.023,.040,.036),.73),6,.22,.018,
                  (.010,.020,.025),(.057,.076,.062))
    rail=grain(surface("Galvanized W-beam",(.29,.32,.34),.35,.73),119,.13,.004)
    print_white=grain(surface("Weathered road marking",(.50,.48,.40),.53),133,.30,.007)
    end_marker=surface("Amber retroreflector",(.48,.19,.033),.30,.43)
    quad("Two-lane asphalt", (0,-70,0),7.6,235,asphalt)
    quad("Shoulder base",(0,-70,-.021),18,238,dust)
    for x in (-3.42,3.42):
        box("White edge stripe",(x,-70,.002),(.095,233.,.004),print_white)
    for y in range(-187,47,9):
        box("Broken centre line",(0,y,.002),(.109,3.02,.004),print_white)
    for x in (-4.18,4.18):
        for z,w in ((.55,.055),(.64,.085),(.72,.055)):
            box("Continuous corrugated crash beam",(x,-71,z),(w,232,.066),rail,.009)
        for j,y in enumerate(range(-186,45,4)):
            box("Crash beam support",(x,y,.345),(.112,.127,.69),rail,.012)
            if j%2==0:
                box("Rail reflector",(x,y+.077,.691),(.096,.026,.040),end_marker,.005)

    ys=[-198+j*4.4 for j in range(59)]
    def ridge(x,y):
        a=max(0,abs(x)-5.3)
        direction=1 if x<0 else .49
        return -.11+direction*(a*.31+2.3*math.sin(y*.048+x*.21)*min(a/7,1)
                        +1.42*math.sin(y*.11-x*.17)*min(a/7,1))
    coords=[5.2+i*1.61 for i in range(17)]
    terrain("Near right embankment",coords,ys,ridge,rock)
    terrain("Near left embankment",sorted(-x for x in coords),ys,ridge,rock)
    def headland(x,y):
        return 4.1+7.7*max(0,math.sin(y*.022+.0042*x*x)) + 3.2*math.cos(x*.051+y*.035)
    terrain("Distant mountain ridgeline",[29+i*4.4 for i in range(29)],
            [-251+j*6.9 for j in range(54)],headland,hinter)
    terrain("Dark shore beyond the opposite lane",[-136+i*3.6 for i in range(33)],
            [-237+j*8.8 for j in range(41)],headland,hinter)
    rng=random.Random(959)
    points=[]
    for i in range(160):
        x=rng.uniform(7.9,29.5)*(-1 if i%3 else 1)
        y=rng.uniform(-208,42)
        points.append((x,y,ridge(x,y),rng.uniform(1.8,5.6)))
    pine_grove(foliage,points)

    lights=[]
    for name,x,z,power,col,w,h in (
        ("Cool dusk sky card",6.6,8.7,3480,(.57,.75,1),15,11),
        ("Low sunset strip",-5.1,3.2,1290,(1,.58,.32),10.3,2.8),
        ("Lavender blue road fill",1.8,4.2,890,(.46,.61,1),9.6,5.3),
    ):
        lamp=area(name,(x,0,z),(0,-2,.62),power,col,w,h,115)
        lights.append(lamp)
    sun=bpy.data.lights.new("Low coastal dusk","SUN")
    sun.energy=.68
    sun.color=(1,.76,.54)
    sun.angle=math.radians(6)
    obj=bpy.data.objects.new("Low coastal dusk",sun)
    bpy.context.collection.objects.link(obj)
    obj.rotation_euler=(1.18,-.46,-.57)
    return lights
