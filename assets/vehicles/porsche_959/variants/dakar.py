"""Apply Dakar stance and sponsor-free period-inspired paint to the licensed 959."""


import bpy

from assets.materials.yub_cinematic import box, pipe, surface


RADIUS = .352


def outfit(vehicle):
    _, _, body, hubs, roll, paint = vehicle
    for hub in hubs.values():
        hub.location.x *= 1.035
        hub.location.z = RADIUS
    for spindle in roll.values():
        # Keep the original rim and rotor dimensions. Add sidewall only to the tyre mesh.
        for obj in spindle.children:
            if obj.name.startswith("Tires_"):
                for vertex in obj.data.vertices:
                    relative = obj.matrix_local @ vertex.co
                    relative.y *= RADIUS/.311
                    relative.z *= RADIUS/.311
                    vertex.co = obj.matrix_local.inverted_safe() @ relative

    nodes, links = paint.node_tree.nodes, paint.node_tree.links
    grid = nodes.new("ShaderNodeTexCoord")
    grid.object = body
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(grid.outputs["Object"],sep.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    bounds = [(0,(.021,.045,.119,1)),(.43,(.145,.095,.057,1)),
              (.47,(.58,.352,.086,1)),(.52,(.82,.78,.65,1))]
    colors = ramp.color_ramp.elements
    colors[0].position,colors[0].color = bounds[0]
    colors[1].position,colors[1].color = bounds[-1]
    for pos, color in bounds[1:-1]:
        colors.new(pos).color = color
    height = nodes.new("ShaderNodeMapRange")
    height.inputs["From Min"].default_value = .15
    height.inputs["From Max"].default_value = .79
    links.new(sep.outputs["Z"], height.inputs[0])
    links.new(height.outputs["Result"], ramp.inputs[0])
    sand = nodes.new("ShaderNodeTexNoise")
    sand.inputs["Scale"].default_value = 47
    sand.inputs["Detail"].default_value = 3
    links.new(grid.outputs["Object"],sand.inputs["Vector"])
    wear = nodes.new("ShaderNodeMapRange")
    wear.inputs["From Min"].default_value = .08
    wear.inputs["From Max"].default_value = .37
    wear.inputs["To Min"].default_value = .49
    wear.inputs["To Max"].default_value = .05
    links.new(sep.outputs["Z"],wear.inputs[0])
    stipple = nodes.new("ShaderNodeMath")
    stipple.operation = 'MULTIPLY'
    links.new(wear.outputs["Result"],stipple.inputs[0])
    links.new(sand.outputs["Fac"],stipple.inputs[1])
    blend = nodes.new("ShaderNodeMixRGB")
    blend.inputs[2].default_value = (.42,.244,.104,1)
    links.new(stipple.outputs[0],blend.inputs[0])
    links.new(ramp.outputs[0],blend.inputs[1])
    shader = nodes.get("Principled BSDF")
    links.new(blend.outputs[0],shader.inputs["Base Color"])
    shader.inputs["Metallic"].default_value = .30

    hardware = surface("Rally equipment | satin black",(.027,.029,.031),.48,.65)
    lens = surface("Auxiliary rally lamp | fluted amber glass",(.81,.59,.32),.22,.37,
                   **{"Coat Weight":.6,"Emission Color":(1,.69,.33,1),"Emission Strength":.20})
    for x in (-.48,-.18,.18,.48):
        for obj in (
            pipe("Period auxiliary lamp housing",(x,-2.00,.43),(x,-2.105,.43),.106,hardware,vertices=36),
            pipe("Period auxiliary lamp glass",(x,-2.105,.43),(x,-2.114,.43),.095,lens,vertices=36),
        ):
            obj.parent = body
    for x in (-.82,.82):
        flap = box("Rear gravel flap",(x,1.53,.23),(.23,.04,.30),hardware,.013,rotation=(.19,0,0))
        flap.parent = body
