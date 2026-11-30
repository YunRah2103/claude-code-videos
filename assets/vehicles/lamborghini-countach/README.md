# Lamborghini Countach LP400 Periscopio

`lamborghini-countach.blend` contains the reusable yellow LP400 master with Chrisaelus's narrow-body exterior, new tobacco cockpit, a longitudinal four-litre V12 with six twin-choke Weber carburettors, and YUB materials and controls. The dashboard, powertrain and underbody include visual approximations. The suspension controls pose the hubs and sprung body.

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

Exterior adapted from [Lamborghini Countach LP400](https://sketchfab.com/3d-models/lamborghini-countach-lp400-cef185a8cd654827b5831f8cbff04ae2) by **Chrisaelus (daelus)**, under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Credit Chrisaelus, link to the source and licence, and indicate modifications when sharing the adapted asset. YUB changes include metre-scale normalization, separating moving panels, rebuilding the cockpit and V12, assigning new materials and adding the rig. The CC BY 4.0 attribution covers the adapted donor material. The original additions were authored for YUB. Vehicle names and marks identify the depicted vehicle.

The shipped master packs its image dependencies and requires no additional downloads. The rebuild uses the [Objaverse mirror of the exact source](https://huggingface.co/datasets/allenai/objaverse/blob/main/glbs/000-028/cef185a8cd654827b5831f8cbff04ae2.glb). Reference material includes [RM Sotheby's Periscopio photography](https://rmsothebys.com/auctions/pa25/lots/r0025-1975-lamborghini-countach-lp400-periscopio-by-bertone/) and [LP400 dimensions and specifications](https://www.lambocars.com/countach-lp400-specs-performance/). Render dependencies are the shared repository warehouse, its [Poly Haven CC0 concrete maps](https://polyhaven.com/a/concrete_floor_worn_001) and Open Sans under Apache 2.0. The paired render additionally requires a private McLaren master built from the user-provided Wire Wheels Club source under its [separate licence](https://wirewheelsclub.com/license/).

## Verify and rebuild

Run checksum verification from the folder containing `MASTER.sha256` and the shipped master. A rebuild can serialize differently from the shipped master.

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
  out/lp400/lamborghini-countach.blend out/asset-cache out/lp400/stills
blender -b --python-exit-code 42 -P "$lp400/lp400_showcase.py" -- \
  out/lp400/lamborghini-countach.blend out/asset-cache out/lp400/frames \
  --mclaren out/mclaren-f1-private.blend --width 960 --samples 7 --fps 12
ffmpeg -framerate 12 -i out/lp400/frames/%04d.png \
  -vf 'tpad=stop_mode=clone:stop_duration=0.30,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir' \
  -frames:v 120 -an -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart out/YUB-Countach-and-McLaren-F1.mp4
```

Use a Cycles build with OpenImageDenoise. The historical procedural study can be rebuilt with `asset.py`. To render the production master with the shared warehouse, use `lp400_showcase.py`.
