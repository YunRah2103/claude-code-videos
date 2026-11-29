"""Adult-scale uniform silhouette for background and mid-distance shots."""
import math

import bpy

from assets.materials.yub_cinematic import ellipsoid, pipe

def officer(materials):
    wool,shirt,skin,shoe=materials
    root=bpy.data.objects.new("Customs inspector — 1.78 m",None)
    bpy.context.collection.objects.link(root)
    def place(obj):
        obj.parent=root
        return obj
    # The face remains in shadow, with a human profile and restrained shoulders.
    place(ellipsoid("Tailored jacket torso",(0,0,1.30),(.215,.128,.317),wool))
    place(ellipsoid("Jacket waist",(0,.004,1.05),(.161,.118,.164),wool))
    place(ellipsoid("Shirt throat",(0,-.102,1.466),(.088,.033,.110),shirt))
    place(pipe("Collar and neck",(0,-.011,1.49),(0,-.026,1.62),.058,skin,.061))
    place(ellipsoid("Head",(0,-.031,1.665),(.092,.097,.124),skin))
    place(ellipsoid("Hair silhouette",(0,.003,1.722),(.086,.086,.068),wool))
    place(ellipsoid("Nose profile",(0,-.121,1.662),(.021,.025,.035),skin))
    for s in (-1,1):
        place(ellipsoid("Ear profile",(s*.081,-.03,1.66),(.022,.024,.035),skin))
        place(ellipsoid("Trouser hip",(s*.087,.014,.91),(.098,.11,.155),wool))
    parts={}
    for s in (-1,1):
        for key,material in (("thigh",wool),("shin",wool),("upper",wool),("fore",wool)):
            parts[s,key]=place(pipe(key,(0,0,0),(0,0,1),1,material,.77))
        parts[s,"foot"]=place(ellipsoid("Service boot",(0,0,0),(.063,.145,.055),shoe))
        parts[s,"hand"]=place(ellipsoid("Relaxed hand",(0,0,0),(.043,.034,.085),skin))
    return root,parts


def officer_at(model, frame):
    from mathutils import Vector
    root,parts=model
    t=(frame-1)/30
    root.location=(-2.70-.12*math.sin(t*.6),2.90-1.00*min(t,2.12),.002+.018*abs(math.sin(t*6)))
    root.rotation_euler[2]=-.13
    for s in (-1,1):
        stride=s*.18*math.sin(t*6.65)
        rise=max(0,s*.12*math.cos(t*6.65))
        hip=(s*.088,0,.94)
        knee=(s*.103,stride*.61,.49+rise*.4)
        ankle=(s*.109,stride,.105+rise)
        shoulder=(s*.178,0,1.432)
        elbow=(s*.225,-stride*.54,1.195)
        wrist=(s*.223,-stride,1.008)
        for key,aa,bb,r in (("thigh",hip,knee,.088),("shin",knee,ankle,.070),
                            ("upper",shoulder,elbow,.074),("fore",elbow,wrist,.060)):
            a,b=Vector(aa),Vector(bb)
            part=parts[s,key]
            part.location=(a+b)/2
            part.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()
            part.scale=(r,r,(b-a).length+.044)
        parts[s,"foot"].location=(s*.109,stride-.056,.058+rise)
        parts[s,"hand"].location=(s*.223,-stride,.976)
