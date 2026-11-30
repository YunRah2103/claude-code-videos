"""Reference-based finish applied to the LP400 donor geometry and existing rig."""
from math import cos, sin, tau
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets.materials.yub_cinematic import grain, mesh, surface
from assets.vehicles.road_car import box, keep_transform, label, line, panel, pipe
from lp400_master import mesh_part, partitions

TITLE = "Lamborghini Countach LP400"


def tune(material, **settings):
    shader = material.node_tree.nodes.get("Principled BSDF")
    for name, value in settings.items():
        shader.inputs[name.replace("_", " ")].default_value = value


def optics(material, scale=90, crosswise=False):
    """Model moulded lens flutes in object space so they follow the panels."""
    tree = material.node_tree
    nodes = tree.nodes
    coord = nodes.new("ShaderNodeTexCoord")
    wave = nodes.new("ShaderNodeTexWave")
    wave.bands_direction = "X"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = scale
    tree.links.new(coord.outputs["Object"], wave.inputs["Vector"])
    shader = nodes.get("Principled BSDF")
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .32
    bump.inputs["Distance"].default_value = .001
    tree.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    if crosswise:
        rows = nodes.new("ShaderNodeTexWave")
        rows.bands_direction = "Y"
        rows.inputs["Scale"].default_value = 105
        tree.links.new(coord.outputs["Object"], rows.inputs["Vector"])
        stipple = nodes.new("ShaderNodeMath")
        stipple.operation = "MULTIPLY"
        tree.links.new(wave.outputs["Fac"], stipple.inputs[0])
        tree.links.new(rows.outputs["Fac"], stipple.inputs[1])
        tree.links.new(stipple.outputs[0], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    rough = nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = .18
    rough.inputs["To Max"].default_value = .33
    tree.links.new(wave.outputs["Fac"], rough.inputs["Value"])
    tree.links.new(rough.outputs[0], shader.inputs["Roughness"])


def lacquer_and_glazing(mat):
    tune(mat["Giallo Fly lacquer"], Base_Color=(.74,.497,.005,1), Metallic=0,
         Roughness=.31, Coat_Weight=.22, Coat_Roughness=.25, Specular_IOR_Level=.24)
    tune(mat["laminated glass"], Base_Color=(.90,.95,.96,1), Roughness=.087,
         IOR=1.38, Specular_IOR_Level=.21)
    tune(mat["satin magnesium"], Base_Color=(.62,.64,.66,1), Roughness=.30, Metallic=.62)
    tune(mat["tobacco hide"], Base_Color=(.265,.093,.046,1), Roughness=.52)
    tune(mat["stitched tobacco inserts"], Base_Color=(.32,.119,.060,1), Roughness=.59)


def exterior(collection, mat):
    amber = mat["amber lens"]
    red = mat["ruby rear lens"]
    reverse = mat["frosted reversing lens"]
    beam = mat["warm sealed beam"]
    tune(amber, Base_Color=(.68,.157,.012,1), Coat_Weight=.33)
    tune(red, Base_Color=(.39,.013,.019,1), Emission_Strength=0, Coat_Weight=.30)
    tune(reverse, Base_Color=(.47,.50,.48,1), Coat_Weight=.32)
    tune(beam, Base_Color=(.62,.65,.62,1), Emission_Strength=.06)
    for material in (amber, red, reverse):
        optics(material, crosswise=True)

    indicator = surface("LP400 | clear ribbed front indicator", (.75,.78,.81), .20,
                        **{"Transmission Weight":.80,"IOR":1.38,"Coat Weight":.22})
    optics(indicator, 82)
    bumper_lens = surface("LP400 | ribbed bumper driving lens", (.58,.63,.66), .23,
                          **{"Coat Weight":.36})
    optics(bumper_lens, 105)
    reflector = surface("LP400 | dark ruby lamp reflector", (.092,.006,.011), .29,
                        **{"Coat Weight":.36})
    for obj in collection.objects:
        if obj.name.startswith("Lamboorghini Countach LP400 Body_Crystal like backlight")                 and obj.data.materials[0].name == "Crystal_like_backlight":
            obj.data.materials[0] = indicator
        if obj.name.startswith("Lamboorghini Countach LP400 Body_Light_0"):
            obj.data.materials[0] = reflector

    trim = mat["textured black trim"]
    metal = mat["satin magnesium"]
    for side in (-1,1):
        # The donor contains the lamp buckets but lacks lenses across their openings.
        x = side*.3605
        box("LP400 | front driving lamp seal", (x,-2.165,.280), (.096,.018,.061), trim, .004)
        box("LP400 | front driving lamp rim", (x,-2.175,.280), (.084,.010,.051), metal, .004)
        box("LP400 | front driving lamp glass", (x,-2.181,.280), (.075,.010,.044), bumper_lens, .004)
        # Discreet gasket and plate illumination beneath the tail panel.
        box("LP400 | number plate lamp", (side*.179,1.936,.454), (.046,.029,.022), trim, .003)
    box("LP400 | period display plate", (0,1.950,.423), (.399,.018,.096), trim, .008,
        (-.14,0,0))
    label("LP400 | display plate lettering", "LP 400", (0,1.965,.400), (1.71,0,3.14159),
          .057, mat["gauge markings"])

    # Preserve the existing wheel placement and separate iron rotor finish from the alloy.
    iron = surface("LP400 | swept iron brake disc", (.29,.28,.27), .40, .78)
    for obj in collection.objects:
        if obj.name.endswith(" | ventilated rotor"):
            obj.data.materials[0] = iron

    # Match the closed lamp skin to the donor nose and retain the original deployed angle.
    for side in ("L","R"):
        hinge = collection.objects[f"LP400 | {side} pop-up hinge"]
        driver = hinge.animation_data.drivers[0].driver
        driver.expression = "0.816 - 0.816 * amount"


def lamp_profile(name, x, z, profile, material):
    """Spin a shallow stamped or moulded cross-section around the lamp axis."""
    segments = 64
    vertices = [(x + r*cos(tau*i/segments), y, z + .946*r*sin(tau*i/segments))
                for r, y in profile for i in range(segments)]
    faces = [(row*segments+i, (row+1)*segments+i, (row+1)*segments+(i+1)%segments,
              row*segments+(i+1)%segments)
             for row in range(len(profile)-1) for i in range(segments)]
    obj = mesh(name, vertices, faces, material)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def sealed_beams(collection, mat):
    """Fit curved sealed beams to the donor buckets at the deployed pose."""
    root = collection.objects[TITLE + " | Placement"]
    glass = mat["warm sealed beam"]
    tune(glass, Base_Color=(.89,.91,.90,1), Roughness=.20, Transmission_Weight=.76,
         IOR=1.42, Coat_Weight=.22, Emission_Strength=0.)
    optics(glass, 56)
    ring = surface("LP400 | sealed beam stainless retaining ring", (.58,.60,.63), .29, .82)
    back = surface("LP400 | vacuum-metalized lamp reflector", (.33,.35,.36), .28, .83)
    root["lamps"] = 1.
    root.update_tag()
    bpy.context.view_layer.update()
    for side, positions in (("L", ((.6156,.5830),(.7752,.5898))),
                            ("R", ((-.6111,.5830),(-.7707,.5898)))):
        hinge = collection.objects[f"LP400 | {side} pop-up hinge"]
        for obj in list(hinge.children):
            if "Crystal like backlight" in obj.name or obj.name.startswith("Headlight.001_light_0"):
                bpy.data.objects.remove(obj, do_unlink=True)
        for x, z in positions:
            lip = lamp_profile("LP400 | sealed beam stainless lip", x, z,
                               ((.061,-1.802),(.064,-1.803),(.0675,-1.7995),(.069,-1.795)), ring)
            lens = lamp_profile("LP400 | convex sealed beam glass", x, z,
                                ((.0001,-1.813),(.018,-1.812),(.037,-1.809),
                                 (.052,-1.806),(.062,-1.801)), glass)
            reflector = pipe("LP400 | sealed beam reflector cup", (x,-1.784,z), (x,-1.796,z),
                             .0618, back, vertices=64)
            bpy.context.view_layer.update()
            for part in (lip, lens, reflector):
                keep_transform(part, hinge)
    root["lamps"] = 0.
    root.update_tag()
    bpy.context.view_layer.update()



def door_fit(collection, mat):
    # The forward portion of each NACA duct is cut into the moving door skin.
    donor = collection.objects["Lamboorghini Countach LP400 Body_Engine.001_0 | body"]
    coordinates, islands = partitions(donor)
    by_parent = {donor.parent: []}
    for faces in islands:
        points = [coordinates[i] for face in faces for i in donor.data.polygons[face].vertices]
        front = min(p.y for p in points)
        end = max(p.y for p in points)
        if -.06 < front < 0 and .19 < end < .25 and min(abs(p.x) for p in points) > .80:
            side = "L" if points[0].x > 0 else "R"
            parent = collection.objects[f"LP400 | {side} scissor hinge"]
        else:
            parent = donor.parent
        by_parent.setdefault(parent, []).extend(faces)
    assert len(by_parent) == 3, "Expected exactly two door-side NACA duct inserts"
    for parent, faces in by_parent.items():
        closed_shell = parent is donor.parent
        obj = mesh_part(donor, "LP400 | door NACA duct liner", faces)
        obj.data.materials.append(donor.data.materials[0])
        obj.matrix_world = donor.matrix_world.copy()
        bpy.context.view_layer.update()
        keep_transform(obj, parent)
        if closed_shell:
            donor_name = donor.name
            donor.name = "LP400 | replaced donor trim"
            obj.name = donor_name
    bpy.data.objects.remove(donor, do_unlink=True)

    for side, sign in (("L", 1), ("R", -1)):
        hinge = collection.objects[f"LP400 | {side} scissor hinge"]
        for obj in list(hinge.children):
            if obj.name.startswith("Tobacco door card"):
                bpy.data.objects.remove(obj, do_unlink=True)
            elif obj.name.startswith(("Door pull recess", "Brushed door pull")):
                transform = obj.matrix_world.copy()
                transform.translation.x += sign * .150
                obj.matrix_world = transform
        card = panel("LP400 | fitted tobacco door trim",
                     [(sign*.885,-.895,.642),(sign*.883,.075,.664),
                      (sign*.879,-.002,.415),(sign*.876,-.745,.414)],
                     mat["tobacco hide"], .046, .012)
        bpy.context.view_layer.update()
        keep_transform(card, hinge)



def cabin_and_engine(collection, mat):
    dash = grain(surface("LP400 | warm charcoal dash vinyl", (.089,.068,.051), .53),
                 310,.16,.00029)
    for name in ("Padded flat 1970s dashboard","Angular driver instrument pod","Passenger glovebox"):
        collection.objects[name].data.materials[0] = dash

    carpet = mat["brown loop carpet"]
    panel("LP400 | carpeted front bulkhead", [(-.706,-.869,.238),(.706,-.869,.238),
          (.682,-.887,.601),(-.682,-.887,.601)], carpet, .022, .009)
    panel("LP400 | matte upper cowl lining", [(-.713,-1.145,.69),(.713,-1.145,.69),
          (.66,-.70,.694),(-.66,-.70,.694)], dash, .017, .009)
    for side in (-1,1):
        panel("LP400 | upholstered kick panel", [(side*.760,-.905,.524),(side*.807,-.580,.460),
              (side*.822,-.539,.247),(side*.754,-.898,.236)], carpet, .018, .007)

    liner = grain(surface("LP400 | satin black engine-bay liner", (.018,.019,.017), .42, .25),
                  180,.14,.0004)
    red_cable = surface("LP400 | red ignition cable jackets", (.33,.022,.016), .47)
    for obj in collection.objects:
        if obj.name.startswith("Ignition lead"):
            obj.data.materials[0] = red_cable
    box("LP400 | aft cabin heat barrier", (0,.590,.649), (.94,.065,.466), liner, .022, (-.21,0,0))
    # Rearward side of the fixed firewall encloses the cabin with the deck raised.
    panel("LP400 | rear cabin firewall", [(-.471,.554,.856),(.471,.554,.856),
          (.437,.504,.982),(-.437,.504,.982)], liner, .022, .007)
    for side in (-1,1):
        panel("LP400 | pressed engine bay closing panel", [(side*.439,.59,.429),(side*.464,1.453,.433),
              (side*.555,1.442,.758),(side*.552,.57,.780)], liner, .025, .009)
        box("LP400 | engine bay tank top", (side*.54,.868,.627), (.127,.426,.093), liner, .028)
        for x in (.455,.493):
            line("LP400 | engine bay loom", [(side*x,.594,.714),(side*x,1.351,.677),
                 (side*(x-.043),1.482,.609)], .005, mat["vulcanised rubber"])


def finish(collection):
    """Refine the loaded master in place and keep additions on its sprung body."""
    body = collection.objects[TITLE + " | Sprung body"]
    before = set(bpy.data.objects)
    materials = {m.name.removeprefix("LP400 | "): m for m in bpy.data.materials
                 if m.name.startswith("LP400 | ")}
    lacquer_and_glazing(materials)
    exterior(collection, materials)
    sealed_beams(collection, materials)
    door_fit(collection, materials)
    cabin_and_engine(collection, materials)
    bpy.context.view_layer.update()
    for obj in sorted(set(bpy.data.objects) - before, key=lambda item: item.name):
        if obj.parent is None:
            keep_transform(obj, body)
        if collection not in obj.users_collection:
            for owner in list(obj.users_collection):
                owner.objects.unlink(obj)
            collection.objects.link(obj)
    bpy.context.view_layer.update()


if __name__ == "__main__":
    output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    collection = bpy.data.collections[TITLE + " | YUB Master"]
    finish(collection)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
