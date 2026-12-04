"""The approved YUB customs inspection warehouse and practicals."""


import bpy

from assets.materials.yub_cinematic import area, box, ellipsoid, grain, pipe, quad, surface, text



def concrete(assets):
    if assets is None:
        return grain(surface("Inspection bay | sealed concrete", (.14,.15,.15),.42),
                     45,.22,.003,(.075,.081,.082),(.20,.21,.20))
    mat=surface("Photoscanned concrete | Poly Haven",(.14,.14,.13),.36)
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    coord=nodes.new("ShaderNodeTexCoord")
    mapping=nodes.new("ShaderNodeVectorMath")
    mapping.operation="SCALE"
    mapping.inputs[3].default_value=6
    links.new(coord.outputs["UV"],mapping.inputs[0])
    shader=nodes.get("Principled BSDF")
    maps={}
    for channel,color_space in (("color","sRGB"),("rough","Non-Color"),("normal","Non-Color")):
        img=nodes.new("ShaderNodeTexImage")
        img.image=bpy.data.images.load(str(assets/f"floor_{channel}.jpg"),check_existing=True)
        img.image.colorspace_settings.name=color_space
        links.new(mapping.outputs[0],img.inputs["Vector"])
        maps[channel]=img
    shade=nodes.new("ShaderNodeMixRGB")
    shade.blend_type="MULTIPLY"
    shade.inputs[0].default_value=1
    shade.inputs[2].default_value=(.46,.50,.55,1)
    links.new(maps["color"].outputs["Color"],shade.inputs[1])
    links.new(shade.outputs[0],shader.inputs["Base Color"])
    rough=nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value=.18
    rough.inputs["To Max"].default_value=.4
    links.new(maps["rough"].outputs["Color"],rough.inputs["Value"])
    links.new(rough.outputs[0],shader.inputs["Roughness"])
    normal=nodes.new("ShaderNodeNormalMap")
    normal.inputs["Strength"].default_value=.37
    links.new(maps["normal"].outputs["Color"],normal.inputs["Color"])
    links.new(normal.outputs[0],shader.inputs["Normal"])
    return mat


def warehouse(assets, fonts):
    steel=grain(surface("Powder-coated steel",(.048,.063,.079),.31,.62),
                52,.28,.01,(.018,.025,.032),(.072,.095,.115))
    oxide=grain(surface("Oxidised ribs",(.083,.048,.032),.52,.4),25,.45,.012)
    walls=grain(surface("Weathered cast concrete",(.12,.13,.135),.64),4,.65,.04,
                (.029,.035,.044),(.17,.19,.21))
    dark=surface("Gasket and rubber",(.015,.019,.021),.68)
    amber=grain(surface("Aged amber enamel",(.29,.128,.030),.46,.25),110,.27,.004)
    cream=surface("Painted lettering",(.69,.64,.54),.58)
    glow=surface("Overhead fluorescent",(.61,.76,.89),.28,
                 **{"Emission Color":(.61,.81,1.,1),"Emission Strength":3.0})
    old_glow=surface("Sodium practical",(.9,.32,.04),.38,
                 **{"Emission Color":(1.,.39,.11,1),"Emission Strength":4.})
    lime=grain(surface("Worn traffic paint",(.27,.17,.064),.65),82,.32,.006)
    bronze=grain(surface("Loading crates",(.105,.057,.027),.53),8,.4,.018)
    silver=surface("Conduit galvanising",(.26,.28,.30),.41,.73)
    quad("Scanned inspection floor",(0,1,-.006),23,31,concrete(assets))
    for x in (-1.35,1.35):
        box("Inspection lane paint",(x,1,.0002),(.035,21,.001),lime)
    for y in (-4.2,1.7,6.2):
        box("Slab expansion joint",(0,y,-.001),(16,.014,.002),dark)
    for x in (-4.95,4.95):
        box("Cast perimeter wall",(x,3,2.65),(.32,22,5.3),walls)
        pipe("Wall cable conduit",(x*.964,-6,2.95),(x*.964,12,2.95),.033,silver)
        pipe("Sprinkler main",(x*.944,-6,4.36),(x*.944,12,4.36),.069,oxide)
        for y in (-5.2,-.4,4.4,9.2):
            box("I-section web",(x*.925,y,2.55),(.22,.13,5.1),steel,.018)
            for yy in (-.16,.16):
                box("I-section flange",(x*.926,y+yy,2.55),(.37,.055,5.1),steel,.014)
            box("Column plinth",(x*.923,y,.27),(.50,.49,.54),walls,.035)
            box("Column baseplate",(x*.923,y,.54),(.44,.42,.047),oxide,.01)
    box("End wall",(0,10.2,2.76),(10,.42,5.52),walls)
    for x in (-2.60,2.53):
        box("Roll-up header casing",(x,9.94,3.95),(3.87,.23,.27),steel,.045)
        box("Roll-up backing",(x,10.,1.95),(3.74,.13,3.94),steel)
        for i in range(29):
            box("Roll-up pressed slat",(x,9.91,.095+i*.132),(3.66,.13,.108),steel,.022)
        for dx in (-1.92,1.92):
            box("Roll-up guide rail",(x+dx,9.84,2.00),(.10,.19,4.0),silver,.013)
    box("Ribbed roof",(0,2,5.35),(10,20,.24),steel)
    for y in (-4.5,-.2,4.15,8.6):
        box("Roof truss bottom chord",(0,y,4.71),(10,.17,.17),steel,.012)
        for i in range(6):
            x=-4.16+i*1.67
            pipe("Roof truss brace",(x-.83,y,4.69),(x+.83,y,5.22),.055,steel)
    for x in (-1.84,1.84):
        for y in (-3.55,-.4,2.8,6.65,8.6):
            for dy in (-.82,.82):
                pipe("Fixture hanger",(x,y+dy,4.48),(x,y+dy,5.1),.019,steel)
            box("Strip housing",(x,y,4.45),(.28,1.99,.15),steel,.025)
            box("Recessed strip lens",(x,y,4.365),(.14,1.83,.025),glow,.015)
            area("Strip practical", (x,y,4.31),(x*.63,y,.21),
                 73 if y<4 else 91,(.66,.80,1),1.70,.19,123)
    for i in range(3):
        y=3.55+i*2.02
        for x in (-3.61,3.79):
            box("Pallet",(x,y,.087),(1.17,1.33,.166),bronze,.031)
            for j in range(2):
                box("Freight crate",(x,y,.48+j*.64),(1.04,1.06,.63),bronze,.018)
                for dx in (-.40,.40):
                    box("Freight crate strap",(x+dx,y-.54,.48+j*.64),(.067,.023,.62),steel,.007)
    for x,y in ((-3.46,-.38),(3.48,-.38),(-3.04,3.19),(3.04,3.19)):
        pipe("Impact bollard",(x,y,.04),(x,y,.93),.074,amber,vertices=24)
        ellipsoid("Bollard cap",(x,y,.92),(.075,.075,.055),amber)
        pipe("Bollard base",(x,y,.015),(x,y,.07),.13,steel)
    box("Bay sign backing",(0,9.69,3.38),(2.80,.08,.48),steel,.023)
    text("Bay lettering","CUSTOMS  /  INSPECTION",(0,9.634,3.39),.145,cream,fonts["bold"])
    for x in (-4.58,4.58):
        box("Sodium lamp housing",(x,6.8,2.76),(.25,.32,.30),oxide,.023)
        ellipsoid("Warm safety lantern",(x,6.62,2.75),(.08,.05,.10),old_glow)
        area("Sodium wall wash",(x,6.32,2.75),(x*.74,7.8,1.1),105,(1,.37,.09),.37,.34,80)
    # Large source shapes create graduated reflections across the Porsche's fenders.
    area("Key strip softbox",(2.44,-2.72,3.59),(0,-.51,.52),530,(.69,.82,1),3.7,.78,112)
    area("Front white card",(-.8,-5.40,2.68),(0,-1.32,.67),192,(.73,.85,1),2.35,2.7,100)
    area("Left warm edge",(-2.91,.66,2.59),(0,-.1,.62),310,(1,.58,.27),3.70,.88,95)
    area("Rear blue veil",(2.84,6.04,3.98),(1,1.6,.61),470,(.25,.52,1),2.3,1.40,95)
    area("Cabin bounce",(2.67,.22,1.73),(0,.1,.77),70,(.98,.77,.55),1.36,.65,91)
    area("Officer rim",(-2.75,3.7,2.44),(-2.1,1.33,.91),102,(.41,.63,1),1.4,1.5,68)
    return steel,amber,cream,dark

