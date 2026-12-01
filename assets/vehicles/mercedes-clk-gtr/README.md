# Mercedes-Benz CLK GTR Straßenversion

Editable Blender master of the silver road coupé with twin oval headlamps, metallic lacquer, an integrated rear wing, multi-spoke alloys, steel brake rotors and a blue-grey tartan cabin. The mesh and procedural materials are original work for YUB. The master uses metres, a 2.670 m wheelbase, a nose pointing along −Y and a tyre contact plane at Z = 0.

## Import and animate

Use Blender 4.3.2 or newer. Open `mercedes-clk-gtr.blend` directly, or append the `Mercedes-Benz CLK GTR | YUB Master` collection via **File → Append → Collection**. The collection is marked for the Asset Browser. The master is self-contained and uses procedural materials.

| Blender control | Purpose |
| --- | --- |
| `Mercedes-Benz CLK GTR \| Placement` | Position or yaw the car with all its controls. |
| `Mercedes-Benz CLK GTR \| Sprung body` | Pose the chassis independently in heave, pitch and roll. |
| `FL/FR/RL/RR \| suspension Z` | Translate each hub vertically. Use about ±0.025 m from rest and inspect wheelhouse clearance. |
| `FL/FR \| steer Z` | Turn the front hubs around local Z. Calipers follow. |
| `FL/FR/RL/RR \| wheel roll X` | Rotate tyres, rims and discs independently of the calipers. Use rolling radii of 0.324 m front and 0.332 m rear. |

The wheel controls are pose controls. The cockpit and panel shapes are visual approximations. The driver-side door can be staged for the cockpit camera. The master has no engine-bay model or suspension physics.

## Source, licence and dependencies

- **Master** — YUB-authored geometry, materials and rig. No third-party vehicle mesh or photographs are included. The repository supplies the editable source. This entry grants no separate public licence to the YUB-authored asset. The Mercedes-Benz name and marks identify the depicted vehicle.
- **Reference** — [RM Sotheby's photography of the 1999 CLK GTR Coupé](https://rmsothebys.com/auctions/lv23/lots/r0016-1999-mercedesbenz-clk-gtr-coupe/) and the [W297 coupé dimensional listing](https://www.auto-data.net/en/mercedes-benz-clk-gtr-coupe-w297-generation-8322). The photographs were used as visual reference only.
- **Donor research** — [Jayrenn Reeve's CC0 Blendkit model](https://www.blendkit.com/asset-gallery-detail/e66a3490-b65c-4db5-98d1-f68e16799507/) required the Full Plan. [Dave Love's Sketchfab listing](https://sketchfab.com/3d-models/mercedes-benz-clk-gtr-fa5a62f49dff495fae5223762ca80553) advertised CC BY 4.0, required sign-in for the official download and had inconclusive source provenance. Neither mesh was used.
- **Showcase** — Existing YUB warehouse rig and camera utilities, [Concrete Floor Worn 001](https://polyhaven.com/a/concrete_floor_worn_001) by Dimitrios Savva and Rico Cilliers ([CC0](https://polyhaven.com/license)), and Open Sans Bold from the OS font package (Apache 2.0). The shared fetch script pins the three concrete map hashes.

## Verify and render

From the repository root, verify the packed master and render with Blender 4.3.2 plus Cycles with OpenImageDenoise. Pass `--font` if Open Sans Bold is installed in another location.

```sh
clk=assets/vehicles/mercedes-clk-gtr
(cd "$clk" && sha256sum -c MASTER.sha256)
bash assets/materials/fetch-cinematic-textures.sh out/asset-cache warehouse
blender -b --python-exit-code 42 -P "$clk/showcase.py" -- \
  stills "$clk/mercedes-clk-gtr.blend" out/asset-cache out/clk/stills --width 1280 --samples 16
blender -b --python-exit-code 42 -P "$clk/showcase.py" -- \
  motion "$clk/mercedes-clk-gtr.blend" out/asset-cache out/clk/frames --width 640 --samples 4 --fps 6
ffmpeg -framerate 6 -i out/clk/frames/%04d.png \
  -vf "tpad=stop_mode=clone:stop_duration=0.60,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" \
  -frames:v 120 -an -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart out/clk/clk-gtr-preview.mp4
```

[Front three-quarter](previews/clk-gtr-front-3q.jpg) · [Rear three-quarter](previews/clk-gtr-rear-3q.jpg) · [Cockpit](previews/clk-gtr-interior.jpg) · [Five-second dolly](previews/clk-gtr-preview.mp4)

The preview uses 30 Blender-rendered frames with motion interpolation to 24 fps. Body surfacing and cabin detail fall below the approved Porsche and Ferrari masters for close-up shots.
