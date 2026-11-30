"""Reusable practicals and background activity for a late-eighties motor trade set."""

import math

from assets.characters.inspector import officer, officer_at
from assets.materials.yub_cinematic import aim, area, box, grain, pipe, surface


def assembly_lane(scene):
    blue = grain(surface("Assembly | navy twill", (.031, .051, .071), .86), 95, .16, .003)
    grey = surface("Assembly | pale uniform collar", (.35, .38, .40), .78)
    skin = surface("Assembly | skin", (.12, .076, .060), .77)
    boots = surface("Assembly | work boots", (.023, .018, .015), .65)
    enamel = grain(surface("Assembly | dark red tool enamel", (.20, .034, .021), .36, .3),
                   45, .14, .004)
    metal = surface("Assembly | burnished hardware", (.22, .23, .22), .43, .65)
    workers = [officer((blue, grey, skin, boots)) for _ in range(2)]
    for x, y in ((-3.55, 1.75), (3.72, 4.9)):
        box("Assembly | mobile tool chest", (x, y, .54), (.88, .54, .82), enamel, .055)
        box("Assembly | black worktop", (x, y, .99), (.96, .62, .09), boots, .024)
        for i in range(4):
            z = .35 + i * .15
            box("Assembly | drawer", (x, y - .283, z), (.79, .026, .129), enamel, .011)
            box("Assembly | pulls", (x, y - .31, z + .02), (.41, .035, .026), metal, .009)
        for dx in (-.34, .34):
            pipe("Assembly | trolley caster", (x + dx, y - .18, .084),
                 (x + dx, y - .11, .084), .08, boots)
    warm = area("Assembly | moving inspection light", (3.1, 1.8, 3.15), (.9, 0, .55),
                186, (1, .74, .49), 1.18, .30, 72)
    return workers, warm


def pose_assembly(activity, frame):
    workers, warm = activity
    seconds = (frame - 91) / 30
    for i, (worker, x, y, direction) in enumerate(zip(
        workers, (-3.12, 3.28), (3.72, 4.78), (1, -1)
    )):
        officer_at(worker, 1 + (frame - 91 + i * 13) % 133)
        root, _ = worker
        root.location.x = x
        root.location.y = y - direction * seconds * .64
        root.rotation_euler.z = math.pi if direction < 0 else 0
    warm.location.y = 1.8 + .36 * seconds
    aim(warm, (.8, 1.1 - .75 * seconds, .56))


def dress_desk(scene):
    desk = scene.objects["Sales | desk"]
    paint = desk.data.materials[0]
    nodes = paint.node_tree.nodes
    links = paint.node_tree.links
    coord = nodes.new("ShaderNodeTexCoord")
    stretch = nodes.new("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (3.6, .16, 2.2)
    links.new(coord.outputs["Object"], stretch.inputs[0])
    pattern = next(node for node in nodes if node.type == "TEX_NOISE")
    links.new(stretch.outputs["Vector"], pattern.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (.040, .015, .006, 1)
    ramp.color_ramp.elements[1].color = (.17, .067, .028, 1)
    links.new(pattern.outputs["Fac"], ramp.inputs[0])
    links.new(ramp.outputs["Color"], nodes.get("Principled BSDF").inputs["Base Color"])
    green = grain(surface("Sales | racing green blotter leather", (.024, .053, .037), .64),
                  128, .20, .002)
    brass = surface("Sales | aged pen clip", (.38, .23, .093), .36, .75)
    pen = surface("Sales | fountain pen lacquer", (.036, .017, .012), .22)
    box("Sales | leather writing pad", (-.10, .01, .960), (.97, .62, .009), green, .008)
    pipe("Sales | fountain pen barrel", (.27, -.18, .973), (.33, .060, .973), .009, pen)
    pipe("Sales | fountain pen nib", (.268, -.188, .973), (.277, -.153, .973), .004, brass)
    return scene.objects["Sales | warm paper key"], scene.objects["Sales | handset"]


def pose_desk(activity, stage, frame):
    key, handset = activity
    if stage == "phone":
        t = (frame - 271) / 30
        tremor = (.006 * math.sin(51 * t) * max(0, math.sin(2 * math.pi * t))) if t < 1.2 else 0
        handset.rotation_euler.z = tremor
    key.location.x = -.65 + .12 * math.sin(frame * .031)
    aim(key, (0, 0, .97))
