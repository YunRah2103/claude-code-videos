# McLaren F1

`mclaren-f1.blend` is an original, reusable YUB Blender vehicle study. Magnesium-silver road car with a central driver's seat, two staggered passenger seats and a BMW S70/2-inspired V12 engine bay with gold heat shielding.
The revised coachwork uses the side and plan views in the [1994 F1 reference drawing](https://getoutlines.com/blueprints/26921/1994-mclaren-f1-coupe-blueprints). Its swept fenders, front optics, roof scoop and rear ventilation are separate modeled regions, and the five-spoke wheels include ventilated discs and fixed calipers. The dashboard, mechanical assemblies and underbody are visual approximations.

## Import and controls

Use Blender 4.3.2 or newer. Choose **File → Append**, open `mclaren-f1.blend`, enter **Collection**, and select **McLaren F1 | YUB Master**. The collection is marked for the Asset Browser and uses metres, with its nose facing −Y, ground at Z = 0 and a 2.718 m wheelbase.

| Control | Use |
| --- | --- |
| `McLaren F1 \| Placement` | Move or yaw the complete assembly. |
| `McLaren F1 \| Sprung body` | Pose pitch, roll and heave independently of the wheels. |
| `FL/FR/RL/RR \| suspension Z` | Move each hub vertically in local metres. |
| `FL/FR \| steer Z` | Turn each front wheel around its local vertical axis. |
| `FL/FR/RL/RR \| wheel roll X` | Spin the wheel in local X. Positive X rolls toward −Y. |
| `Left/Right \| door hinge` | Open the right door using local X +74°, Y −17° and Z −9°. Mirror the Y and Z values for the left door. |
| `Engine cover \| hinge X` | Rotate local X to expose the engine bay. |

Suspension controls provide poseable hub travel. The door and lamp pivots are intended for cinematic posing and animation.

## Rights, attribution and dependencies

The geometry, procedural materials and pose controls are original YUB project work. YUB may use and modify this asset in its productions. The master has no third-party mesh or texture dependencies. Vehicle names and marks identify the depicted vehicles. Reference photos were used for visual study and are absent from the master.

Visual references include [McLaren F1 design](https://cars.mclaren.com/f1-design), [Petersen Automotive Museum's 1995 F1](https://www.petersen.org/vehicle-spotlights/mclaren-f1-9d5r4-ttnff-yw2fg-29axl-e8hys) and [chassis dimensions](https://en.wheelsage.org/mclaren/f1/1993-98/worldwide/mclaren_f1_1/specifications).

The Wire Wheels Club free listing provides a possible future upgrade under its [source licence](https://wirewheelsclub.com/license/). The listed Drive mirror supplied a Ford Mustang archive when checked, and the MediaFire mirror could not be reached. No donor geometry was imported.

The build uses Blender and the repository's shared YUB surface helpers and pose utilities. The warehouse renders use the existing Poly Haven CC0 concrete maps and Open Sans under Apache 2.0. The master opens independently of the build and render scripts.

## Verify, rebuild and render

Run these commands from the repository root.

```sh
mkdir -p out
(cd assets/vehicles/mclaren-f1 && sha256sum -c MASTER.sha256)
blender -b --python-exit-code 42 -P assets/vehicles/mclaren-f1/asset.py -- out/mclaren-f1.blend
bash assets/materials/fetch-cinematic-textures.sh out/asset-cache warehouse
blender -b --python-exit-code 42 -P assets/vehicles/road_car_showcase.py -- \
  mclaren-f1 out/asset-cache out/road-car-stills
blender -b --python-exit-code 42 -P assets/vehicles/road_car_showcase.py -- \
  motion out/asset-cache out/road-car-frames --width 864 --samples 8
ffmpeg -framerate 24 -i out/road-car-frames/%04d.png -frames:v 120 \
  -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart out/YUB-F1-and-LP400.mp4
```

Use a Cycles build with OpenImageDenoise when rendering. A rebuilt Blender file can serialize differently from the checked-in master.
