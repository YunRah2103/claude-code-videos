"""Grounded government-office set and a restrained signature insert."""

import math

import bpy

from assets.characters.inspector import officer
from assets.materials.yub_cinematic import (area, box, ellipsoid, grain, imaged,
                                            photographic_material, pipe, quad, surface, text)


def office(assets,fonts):
    walnut=photographic_material("Walnut veneer on paperwork desk",assets,"walnut_veneer",(2,1),
                                 (.38,.30,.24))
    edges=grain(surface("Dark lacquered hardwood",(.069,.035,.022),.33,.07),6,.30,.006,
                (.038,.017,.012),(.14,.073,.044))
    plaster=grain(surface("Office plaster",(.17,.164,.143),.72),19,.32,.017,
                  (.069,.074,.073),(.21,.205,.174))
    paper=grain(surface("Archive stock",(.65,.57,.43),.79),190,.10,.002)
    grey=surface("Burnished brass hardware",(.35,.25,.12),.34,.69)
    ink=surface("Black signwriting",(.023,.028,.029),.83)
    wool=grain(surface("Dark worsted wool",(.008,.012,.019),.79,
                       **{"Sheen Weight":.08,"Specular IOR Level":.19}),185,.22,.001)
    shirt=surface("Low-contrast collar",(.037,.040,.043),.78)
    skin=surface("Subdued hand and profile",(.10,.055,.032),.58,
                 **{"Subsurface Weight":.045,"Specular IOR Level":.27})
    leather=grain(surface("Desk blotter",(.016,.020,.023),.62),280,.29,.002)
    window=surface("Cool frosted window",(.31,.40,.51),.41,
                   **{"Emission Color":(.41,.61,.95,1),"Emission Strength":.82})

    box("Oak floor structure",(0,1,-.10),(9,11,.20),edges)
    for i in range(29):
        x=-4.3+i*.30
        box("Oak plank",(x,1,.003),(.294,10,.008),edges,.004)
    box("Plaster wall",(0,3.88,1.94),(10,.23,3.88),plaster)
    box("Side plaster wall",(4.84,0,1.94),(.25,9,3.88),plaster)
    box("Panelled wall base",(0,3.72,.44),(10,.12,.87),edges,.015)
    for x in (-3.72,-2.56,-1.4,-.24,.92,2.08,3.24,4.40):
        box("Wall panel division",(x,3.645,.48),(.054,.041,.78),grey,.008)
    for x in (-2.18,1.53):
        box("Glazed recess", (x,3.71,2.35),(2.09,.074,1.96),window,.025)
        for i in range(3):
            offset=(i-1)*.71
            box("Painted window stile",(x+offset,3.653,2.35),(.060,.063,1.96),edges,.006)
        for z in (1.38,1.99,2.63,3.32):
            box("Painted window crossrail",(x,3.642,z),(2.12,.070,.062),edges,.007)
        box("Projecting sill",(x,3.59,1.36),(2.19,.211,.068),edges,.013)
    fabric=grain(surface("Linen window curtains",(.081,.078,.062),.77,
                        **{"Sheen Weight":.18}),100,.17,.007)
    for x in (-3.14,-1.16,.51,2.58):
        for j in range(7):
            dx=(j-3)*.054
            box("Heavy linen window fold",(x+dx,3.565+.026*math.cos(j*1.7),2.35),(.064,.057,2.22),fabric,.020)
    box("Document cabinet",(-2.5,2.54,.60),(1.7,.77,1.2),edges,.027)
    for k in range(4):
        z=.16+k*.269
        box("Archive drawer",(-2.5,2.14,z),(1.61,.057,.245),edges,.015)
        pipe("Drawer handle",(-2.62,2.10,z),(-2.38,2.10,z),.014,grey)
    for i in range(12):
        h=.21+(i%5)*.035
        book=surface(f"Binder cloth {i}",((.041,.055,.061),(.072,.063,.044),(.073,.034,.029))[i%3],.74)
        box("Cloth-bound archive binder",(-3.16+i*.107,2.55,1.22+h/2),(.091,.32,h),book,.009)
    for dx in (-.91,.91):
        for dy in (-.42,.42):
            box("Bevelled desk leg",(dx,dy,.45),(.16,.17,.90),edges,.018)
    box("Inset front apron",(0,-.552,.768),(2.06,.14,.221),edges,.020)
    for x in (-.66,0,.66):
        box("Panelled desk joinery",(x,-.633,.779),(.525,.025,.161),walnut,.017)
    box("Desk timber slab",(0,0,.91),(2.21,1.17,.103),edges,.032)
    quad("Scanned walnut desktop",(0,0,.963),2.18,1.14,walnut)
    box("Leather writing pad",(.105,-.015,.973),(.72,.53,.020),leather,.012)
    for i in range(10):
        sheet=quad("Stacked regulation drafts",(-.69+(i%4)*.009,.14-i*.003,.968+i*.0021),.275,.356,paper)
        sheet.rotation_euler.z=.04+i*.018
    for i in range(4):
        box("Folded document portfolio",(-.57+i*.010,.081+i*.015,.996+i*.007),
            (.310,.229,.012),edges,.003,rotation=(0,0,-.07+i*.027))
    box("Steel filing tray",(.73,.165,.977),(.327,.37,.022),grey,.014)
    for i in range(4):
        sheet=quad("Filed pages",(.72,.163-i*.004,.993+i*.002),.26,.31,paper)
        sheet.rotation_euler.z=-.10-i*.018
    version=imaged("Application under review",assets/"rule_unsigned.png",.80)
    signed=imaged("Signed recommendation",assets/"rule_signed.png",.80)
    top=quad("Show or Display draft",(.093,-.036,.987),.242,.325,version)
    top.rotation_euler.z=-.095

    box("Library brass lamp base",(-.77,-.33,.995),(.25,.18,.064),grey,.026)
    pipe("Lamp stem",(-.77,-.33,1.015),(-.77,-.33,1.371),.021,grey)
    shade=surface("Dark green lamp shade",(.019,.068,.043),.33,.12)
    box("Banker's lamp enamel shade",(-.77,-.28,1.399),(.337,.175,.102),shade,.041)
    area("Warm banker's lamp",(-.72,-.25,1.345),(-.18,-.04,.98),15,(1,.71,.40),.27,.12,122)
    area("Cold window wash",(-1.88,2.46,2.53),(.17,.10,1.00),211,(.46,.65,1),1.50,1.95,93)
    area("Office warm relay",(2.05,-1.6,2.28),(-.27,.2,.97),92,(1,.71,.47),1.08,1.20,107)
    area("Paper macro softbox",(-.33,-.57,1.68),(.12,-.04,.98),14,(1,.83,.65),.49,.25,112)

    people=(officer((wool,shirt,skin,leather)),officer((wool,shirt,skin,leather)))
    pen_root=bpy.data.objects.new("Executive pen and writing hand",None)
    bpy.context.collection.objects.link(pen_root)
    def attach(obj):
        obj.parent=pen_root
    attach(pipe("Pen nib",(0,0,0),(.017,.014,.048),.0012,grey,.0055))
    attach(pipe("Lacquered pen barrel",(.016,.013,.046),(.054,.041,.137),.0071,ink,.0064,22))
    attach(pipe("Pen ferrule",(.018,.014,.048),(.024,.019,.063),.0075,grey))
    attach(ellipsoid("Writing knuckles",(.057,.018,.056),(.041,.034,.024),skin))
    for i in range(4):
        attach(ellipsoid("Rounded finger joint",(.021+i*.018,.001-i*.004,.037+i*.002),(.009,.017,.011),skin))
    attach(pipe("Wrist and suit sleeve",(.092,.038,.061),(.270,.080,.117),.043,wool,.062))
    return top,version,signed,pen_root,people
