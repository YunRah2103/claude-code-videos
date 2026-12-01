# 1989 Nissan Skyline R32 GT-R

The YUB master is `nissan-r32-gtr.blend`. It uses a gun-grey metallic finish with a clear coat, fitted front lenses and four round rear lights, 16-inch-style five-spoke alloys, independent calipers and discs, and a right-hand-drive cockpit with cloth seats, a three-spoke steering wheel and a manual shifter. Vehicle materials are procedural. The master opens without external textures or add-ons.

## Import and pose

Open in Blender 4.3.2 or newer. To use the car in another scene, choose **File → Append** and select `Collection → Nissan Skyline R32 GT-R | YUB Master`. The same collection is marked for the Asset Browser. The car uses metres, with the nose along −Y, ground at Z = 0, a 2.615 m wheelbase and a 1.480 m hub track. The hub naming follows the driver’s orientation. The car's left is +X.

| Control | Use |
| --- | --- |
| `R32 \| Placement` | Translate and yaw the entire car. |
| `R32 \| Sprung body` | Pose body pitch, roll and heave independently of the hubs. |
| `R32 \| FL/FR/RL/RR suspension Z` | Add a vertical offset to the neutral hub height of 0.316 m. Start within ±0.035 m for passing shots. |
| `R32 \| FL/FR/RL/RR steer Z` | Turn the hubs and calipers on local Z. Use the two front hubs for steering. |
| `R32 \| FL/FR/RL/RR roll X` | Spin the tyres, alloys, hubs and rotors on local X. Positive X rolls towards the nose. Use 0.316 m as the effective rolling radius. |

The suspension motion is keyed directly. The model has a closed bonnet and fixed doors. The cockpit, fascia and underbody use simplified geometry. The source is a stock-looking low-poly shell and sharp contours are visible at extreme macro distances.

## Licence and build

The source file is W1ZZERZ's [Low poly Nissan Skyline GT-R VIII (R32)](https://sketchfab.com/3d-models/low-poly-nissan-skyline-gt-r-viii-r32-f7865db326074f28a9f08e2b0a8b6540), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original attribution, mirror URL and modification notice are in [SOURCE-LICENSE.txt](SOURCE-LICENSE.txt). The wheelbase and track come from [Nissan Heritage's 1989 road GT-R specifications](https://www.nissan-global.com/EN/HERITAGE_COLLECTION/skyline_gt-r_1989.html).

Verify the bundled model and master with:

```sh
(cd assets/vehicles/nissan-r32-gtr && sha256sum -c SHA256SUMS)
```

Build the master from the bundled input with Blender 4.3.2:

```sh
car=assets/vehicles/nissan-r32-gtr
blender -b --python-exit-code 42 -P "$car/asset.py" -- \
  "$car/source/w1zzerz-r32.glb" "$car/nissan-r32-gtr.blend"
```

A new Blender save can serialize the same asset differently.

## Render

`showcase.py` uses the YUB road-car warehouse, locked concrete maps, light rig, camera and Cycles/AgX grade used for the other vehicle masters. Use a Blender build with OpenImageDenoise and install Open Sans or supply `--font`.

```sh
car=assets/vehicles/nissan-r32-gtr
bash assets/materials/fetch-cinematic-textures.sh out/asset-cache warehouse
blender -b --python-exit-code 42 -P "$car/showcase.py" -- \
  stills out/asset-cache out/r32/stills --width 1600 --samples 36
blender -b --python-exit-code 42 -P "$car/showcase.py" -- \
  motion out/asset-cache out/r32/frames --width 960 --samples 9 --fps 24
ffmpeg -framerate 24 -i out/r32/frames/%04d.jpg -frames:v 120 \
  -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart out/r32/YUB-Nissan-R32-GT-R-Preview.mp4
```

The still preset covers front three-quarter, rear three-quarter and the cockpit. The preview is a silent five-second dolly around the stationary car.
