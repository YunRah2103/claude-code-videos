"""Render clean period sales inserts using the episode's existing Blender set."""

from pathlib import Path
from types import SimpleNamespace
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from picture import bpy, build, camera, pose, area, box, pipe, surface, horizontal_text


def render(output):
    fonts = Path("/usr/share/fonts/truetype")
    regular = fonts / "liberation/LiberationSerif-Regular.ttf"
    if not regular.exists():
        regular = fonts / "liberation2/LiberationSerif-Regular.ttf"
    serif = regular
    mono = regular.with_name("LiberationMono-Bold.ttf")
    args = SimpleNamespace(samples=40, scale=100, font=serif)
    for mode in ("orders", "phone", "receipt"):
        scene, _, _ = build(mode, args)
        scene.render.threads_mode = "FIXED"
        scene.render.threads = 5
        scene.cycles.adaptive_threshold = .025
        scene.cycles.adaptive_min_samples = 12
        scene.cycles.seed = 19
        scene.cycles.use_denoising = False
        scene.view_settings.exposure = -1.05
        for item in scene.objects:
            if item.type == "LIGHT":
                item.hide_render = True
        area("Desk lamp pool", (-.31, -.31, 1.55), (0, 0, .98),
             43, (1, .74, .49), .29, .24, 85)
        area("Office window", (.40, .70, 1.69), (.14, .10, .98),
             30, (.65, .79, 1), .50, .30, 95)
        area("Desk bounce", (-.8, .6, 1.23), (0, 0, .98),
             8, (1, .85, .64), .45, .25, 100)

        ink = surface("Red typewriter ribbon", (.17, .024, .012), .77)
        grey = surface("Graphite ribbon", (.016, .019, .018), .82)
        aged_brass = surface("Age-darkened brass", (.28, .16, .055), .36, .7)
        font = bpy.data.fonts.load(str(mono))
        for name in ("document heading", "document label", "figure", "reconstruction notice"):
            scene.objects[f"Sales | {name}"].hide_render = True
        for item in scene.objects:
            if item.name.startswith("Sales | form rule"):
                item.hide_render = True
        rows = (
            (.153, .019, "F40  /  SALES RECORD", grey),
            (.102, .016, "REPORTED SALE   1990" if mode == "receipt" else "ALLOCATION REGISTER", grey),
            (.020, .038, "£1,000,000" if mode == "receipt" else "F40 ORDERS", ink),
            (-.037, .015, "NIGEL MANSELL" if mode == "receipt" else "WAITING LIST", grey),
            (-.148, .012, "RECONSTRUCTION", grey),
        )
        for y, size, message, material in rows:
            horizontal_text(message, message, (0, y, .980), size, material, font)
        for y in (.068, -.078, -.114):
            box("Printed rule", (0, y, .9793), (.29, .00075, .0003), grey)
        for dy in (-.012, .012):
            pipe("File clip", (-.126, .226 + dy, .983), (-.071, .226 + dy, .983),
                 .00155, aged_brass)
        pipe("File clip curve", (-.126, .214, .983), (-.126, .238, .983),
             .00155, aged_brass)

        cam = camera("Sales insert camera", 49, 9)
        scene.camera = cam
        if mode == "phone":
            pose(cam, (.67, -.36, 1.43), (.48, .09, 1.025), (.52, .095, 1.066))
            cam.rotation_euler.rotate_axis("Z", -.085)
        elif mode == "receipt":
            pose(cam, (.16, -.38, 1.59), (0, .018, .98), (0, .018, .98))
            cam.rotation_euler.rotate_axis("Z", .08)
        else:
            pose(cam, (-.29, -.41, 1.77), (.005, .02, .98), (0, .04, .98))
            cam.rotation_euler.rotate_axis("Z", -.10)
        scene.render.filepath = str(output / f"{mode}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    target = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    target.mkdir(parents=True, exist_ok=True)
    render(target)
