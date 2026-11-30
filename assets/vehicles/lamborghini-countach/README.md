# Lamborghini Countach LP400 Periscopio

The reusable Giallo Fly LP400 master retains Chrisaelus's narrow-body Periscopio exterior, including the roof recess, side NACA ducts and period wheels. The final pass adds softer lacquer and glazing, ribbed signal lenses, convex sealed beams, fitted tobacco door trim and black engine-bay liners. The cockpit, V12 and underbody are visual approximations. The donor tyre textures retain later Goodyear Eagle F1 sidewall markings. The suspension is a pose rig.

## Warehouse preview gallery

![Lamborghini Countach LP400 front three-quarter view](previews/YUB-Countach-LP400-Front.png)

![Lamborghini Countach LP400 rear three-quarter view](previews/YUB-Countach-LP400-Rear.png)

[Side profile](previews/YUB-Countach-LP400-Side.png) ·
[Tobacco interior](previews/YUB-Countach-LP400-Interior.png) ·
[V12 engine bay](previews/YUB-Countach-LP400-Engine.png) ·
[Scissor doors and pop-up lamps deployed](previews/YUB-Countach-LP400-Doors-Open.png)

All six stills are 1920 × 1080, rendered with Blender 4.3.2 Cycles, up to 96 adaptive samples and OpenImageDenoise. The final pass uses the shared YUB customs warehouse with car-specific lighting and colour management. The geometry, stance, cockpit and engine finish were checked against [RM Sotheby's photographs of chassis 1120062](https://rmsothebys.com/auctions/ve17/lots/r149-1975-lamborghini-countach-lp400-periscopio-by-bertone/) and the stills were reviewed alongside YUB's approved Porsche 959 warehouse preview.

## Import and animate

Use Blender 4.3.2 or newer. Open the master directly, or choose **File → Append**, open the file, enter **Collection**, and select **Lamborghini Countach LP400 | YUB Master**. The marked asset collection uses metres. The nose faces −Y, the ground is at Z = 0 and the wheelbase is 2.450 m.

Use the placement object's custom properties to keyframe the following poses. Each property runs from 0 (closed) to 1 (open).

| Property | Function |
| --- | --- |
| `door_L`, `door_R` | Raise each scissor door independently. |
| `lamps` | Raise both pop-up sealed beams. |
| `engine_cover` | Lift the hinged deck to reveal the V12. |

Use **Lamborghini Countach LP400 \| Placement** to place the whole asset and **Lamborghini Countach LP400 \| Sprung body** to pose ride height, pitch and roll. The **LP400 \| FL/FR/RL/RR suspension Z** objects move individual hubs vertically. **FL/FR steer Z** turns the front hubs and calipers. **FL/FR/RL/RR roll X** spins the wheels and rotors independently of the calipers.

## Licence, credit and dependencies

Exterior adapted from [Lamborghini Countach LP400](https://sketchfab.com/3d-models/lamborghini-countach-lp400-cef185a8cd654827b5831f8cbff04ae2) by **Chrisaelus (daelus)**, under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Credit Chrisaelus, link to the source and licence, and indicate modifications when sharing the adapted asset. YUB changes include metre-scale normalization, separating moving panels, rebuilding the cockpit and V12, assigning new materials, refitting the door-side intake liners and adding the rig. The CC BY 4.0 attribution covers the adapted donor material. The original additions were authored for YUB. Vehicle names and marks identify the depicted vehicle.

The shipped master packs its image dependencies and requires no additional downloads. The rebuild uses the [Objaverse mirror of the exact source](https://huggingface.co/datasets/allenai/objaverse/blob/main/glbs/000-028/cef185a8cd654827b5831f8cbff04ae2.glb). Reference material includes [RM Sotheby's Periscopio photography](https://rmsothebys.com/auctions/pa25/lots/r0025-1975-lamborghini-countach-lp400-periscopio-by-bertone/) and [LP400 dimensions and specifications](https://www.lambocars.com/countach-lp400-specs-performance/). Render dependencies are the shared repository warehouse, its [Poly Haven CC0 concrete maps](https://polyhaven.com/a/concrete_floor_worn_001) and Open Sans under Apache 2.0. The paired render additionally requires a private McLaren master built from the user-provided Wire Wheels Club source under its [separate licence](https://wirewheelsclub.com/license/).

## Verify and rebuild

Run checksum verification from the folder containing `MASTER.sha256` and the shipped master. The delivered file was refined in place from commit `6bd32b5`. The donor-source rebuild applies the same finish, and its serialized checksum can differ.

```sh
sha256sum -c MASTER.sha256
```

Run the rebuild from the repository root.

```sh
lp400=assets/vehicles/lamborghini-countach
mkdir -p out/lp400
curl -fL https://huggingface.co/datasets/allenai/objaverse/resolve/main/glbs/000-028/cef185a8cd654827b5831f8cbff04ae2.glb -o out/lp400/source.glb
(cd out/lp400 && sha256sum -c ../../"$lp400"/SOURCE.sha256)
blender -b --python-exit-code 42 -P "$lp400/lp400_master.py" -- \
  out/lp400/source.glb out/lp400/lamborghini-countach.blend
bash assets/materials/fetch-cinematic-textures.sh out/asset-cache warehouse
blender -b --python-exit-code 42 -P "$lp400/lp400_showcase.py" -- \
  out/lp400/lamborghini-countach.blend out/asset-cache out/lp400/stills \
  --width 1920 --samples 96
blender -b --python-exit-code 42 -P "$lp400/lp400_showcase.py" -- \
  out/lp400/lamborghini-countach.blend out/asset-cache out/lp400/frames \
  --mclaren out/mclaren-f1-private.blend --width 960 --samples 5 --fps 10
ffmpeg -framerate 10 -i out/lp400/frames/%04d.png \
  -vf 'tpad=stop_mode=clone:stop_duration=0.30,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir' \
  -frames:v 120 -an -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart out/YUB-Countach-and-McLaren-F1.mp4
```

Use a Cycles build with OpenImageDenoise. The historical procedural study can be rebuilt with `asset.py`. To render the production master with the shared warehouse, use `lp400_showcase.py`.
