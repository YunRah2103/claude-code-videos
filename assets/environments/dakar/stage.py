"""Dune track, service backdrop and sunlit dust for YUB Dakar reconstructions."""

from math import cos, exp, sin, tanh
from random import Random

import bpy

from assets.materials.yub_cinematic import box, ellipsoid, grain, mesh, surface


def lane(y):
    return sin(.059*y+.32) + .47*sin(.139*y)


def elevation(x, y):
    dune = 2.6 * sin(.085*x+.037*y) + 1.2 * cos(.105*x-.067*y)
    dune += 2.1 * tanh(2.7*sin(.054*x+.069*y+.65))
    shoulder = 1 - exp(-((x-1.1*sin(y*.024))/11.3)**2)
    track = .22*sin(.21*y) + .12*cos(.58*y+.17*x) + .04*sin(1.4*y+.7*x)
    return track + shoulder*(dune + 1.74*sin(.019*x-.037*y+.6))


def sand_material():
    mat = grain(surface("Ochre sand | fine grain", (.46,.27,.12), .77),
                74, .25, .028, (.25,.112,.043), (.66,.38,.177))
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    ripple = nodes.new("ShaderNodeTexWave")
    ripple.bands_direction = 'Y'
    ripple.inputs["Scale"].default_value = 5
    ripple.inputs["Distortion"].default_value = 1.8
    links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"], ripple.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .32
    bump.inputs["Distance"].default_value = .018
    links.new(ripple.outputs["Color"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], nodes.get("Bump").inputs["Normal"])

    def calc(op, *inputs):
        node = nodes.new("ShaderNodeMath")
        node.operation = op
        for index,value in enumerate(inputs):
            if isinstance(value,(float,int)):
                node.inputs[index].default_value = value
            else:
                links.new(value,node.inputs[index])
        return node.outputs[0]

    pos = nodes.new("ShaderNodeSeparateXYZ")
    links.new(nodes.new("ShaderNodeNewGeometry").outputs["Position"],pos.inputs[0])
    x,y = pos.outputs["X"],pos.outputs["Y"]
    centre = calc("ADD",calc("SINE",calc("MULTIPLY_ADD",y,.059,.32)),
                  calc("MULTIPLY",.47,calc("SINE",calc("MULTIPLY",y,.139))))
    distance = calc("ABSOLUTE",calc("SUBTRACT",calc("ABSOLUTE",calc("SUBTRACT",x,centre)),.80))
    edge = calc("ADD",.065,calc("MULTIPLY",nodes.get("Noise Texture").outputs["Fac"],.104))
    treads = calc("MULTIPLY",.29,calc("GREATER_THAN",edge,distance))
    shade = nodes.new("ShaderNodeMixRGB")
    shade.blend_type = "MULTIPLY"
    shade.inputs[2].default_value = (.63,.51,.42,1)
    links.new(treads,shade.inputs[0])
    links.new(nodes.get("Color Ramp").outputs[0],shade.inputs[1])
    links.new(shade.outputs[0],nodes.get("Principled BSDF").inputs["Base Color"])
    return mat


def ground():
    # Denser sampling along the driven corridor keeps each hub on the terrain.
    xs = list(range(-185, -12, 3)) + [i*.42 for i in range(-28,29)] + list(range(12,186,3))
    ys = [i*.61 for i in range(-345,169)]
    stride = len(xs)
    verts = [(x,y,elevation(x,y)) for y in ys for x in xs]
    faces = [(k,k+1,k+stride+1,k+stride) for k in range(len(verts)-stride)
             if k%stride != stride-1]
    terrain = mesh("Dakar | dunes and wheel corridor", verts, faces, sand_material())
    for face in terrain.data.polygons:
        face.use_smooth = True
    rng = Random(959)
    rock = grain(surface("Weathered desert stone",(.24,.148,.083),.82),22,.38,.03)
    for _ in range(48):
        x = rng.choice((-1,1))*rng.uniform(2.0,8.0)
        y = rng.uniform(-155,10)
        size = rng.uniform(.04,.22)
        ellipsoid("Loose stone",(x,y,elevation(x,y)-size*.2),
                  (size,size*rng.uniform(.8,1.6),size*.66),rock)
    return terrain


def daylight(scene):
    world = scene.world
    nodes = world.node_tree.nodes
    nodes.clear()
    sky = nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_elevation = .24
    sky.sun_rotation = 1.15
    sky.sun_size = .014
    sky.sun_intensity = .74
    sky.altitude = .42
    sky.dust_density = 2.6
    bg = nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = .43
    out = nodes.new("ShaderNodeOutputWorld")
    world.node_tree.links.new(sky.outputs[0], bg.inputs[0])
    world.node_tree.links.new(bg.outputs[0], out.inputs["Surface"])
    scene.view_settings.exposure = -.55
    return sky


def dust_clouds(count=19):
    mat = bpy.data.materials.new("Dakar | airborne sand")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.remove(nodes.get("Principled BSDF"))
    coords = nodes.new("ShaderNodeTexCoord")
    texture = nodes.new("ShaderNodeTexNoise")
    texture.inputs["Scale"].default_value = 4.6
    texture.inputs["Detail"].default_value = 2
    links.new(coords.outputs["Generated"], texture.inputs["Vector"])
    distance = nodes.new("ShaderNodeVectorMath")
    distance.operation = "DISTANCE"
    distance.inputs[1].default_value = (.5,.5,.5)
    links.new(coords.outputs["Generated"],distance.inputs[0])
    edge = nodes.new("ShaderNodeMapRange")
    edge.inputs["From Min"].default_value = .13
    edge.inputs["From Max"].default_value = .5
    edge.inputs["To Min"].default_value = 1
    edge.inputs["To Max"].default_value = 0
    links.new(distance.outputs["Value"],edge.inputs["Value"])
    density = nodes.new("ShaderNodeMath")
    density.operation = "MULTIPLY"
    links.new(edge.outputs["Result"],density.inputs[0])
    links.new(texture.outputs["Fac"],density.inputs[1])
    volume = nodes.new("ShaderNodeVolumePrincipled")
    volume.inputs["Color"].default_value = (.58,.32,.14,1)
    volume.inputs["Anisotropy"].default_value = .46
    strength = nodes.new("ShaderNodeMath")
    strength.operation = "MULTIPLY"
    strength.inputs[1].default_value = 2.2
    links.new(density.outputs[0],strength.inputs[0])
    links.new(strength.outputs[0],volume.inputs["Density"])
    links.new(volume.outputs["Volume"],nodes.get("Material Output").inputs["Volume"])
    return [ellipsoid("Wake of airborne sand",(0,0,0),(1,1,1),mat) for _ in range(count)]


def service_area(x, y):
    z = elevation(x,y)
    canvas = grain(surface("Sun-worn service canvas",(.27,.17,.091),.92),200,.24,.009)
    dark = surface("Service tools | painted steel",(.065,.084,.091),.48,.57)
    wood = grain(surface("Plywood travel case",(.20,.116,.052),.75),26,.34,.015)
    box("Canvas shelter", (x+4.1,y+3,2.2+z),(5.7,4.8,.065),canvas,.022,
        rotation=(.08,-.055,0))
    for dx in (1.35,6.85):
        for dy in (.73,5.27):
            box("Telescopic shelter post",(x+dx,y+dy,1.12+z),(.046,.046,2.27),dark,.006)
    for j in range(3):
        box("Field equipment chest",(x+3.15+j*.95,y+3.65,.23+z),(.81,.58,.45),wood,.022)
        box("Steel chest lid",(x+3.15+j*.95,y+3.65,.47+z),(.85,.6,.07),dark,.021)
