# Lamborghini Countach LP400

`lamborghini-countach.blend` is an original, reusable YUB Blender vehicle study. Yellow narrow-body LP400 Periscopio with a wingless tail, side NACA ducts, scissor doors, pop-up headlamps and a longitudinal V12 bay.
The revised wedge uses the [1974 LP400 side reference](https://findblueprints.com/catalog/cars/lamborghini/lamborghini-countach-l-p400-coupe-1974) and dimensions in the sources below. It adds separate bonnet lamps, fitted NACA mouths, rear cooling boxes and period-style wheels. The wheels include brake discs and fixed calipers. The dashboard, mechanical assemblies and underbody are visual approximations.

## Import and controls

Use Blender 4.3.2 or newer. Choose **File → Append**, open `lamborghini-countach.blend`, enter **Collection**, and select **Lamborghini Countach LP400 | YUB Master**. The collection is marked for the Asset Browser and uses metres, with its nose facing −Y, ground at Z = 0 and a 2.450 m wheelbase.

| Control | Use |
| --- | --- |
| `Lamborghini Countach LP400 \| Placement` | Move or yaw the complete assembly. |
| `Lamborghini Countach LP400 \| Sprung body` | Pose pitch, roll and heave independently of the wheels. |
| `FL/FR/RL/RR \| suspension Z` | Move each hub vertically in local metres. |
| `FL/FR \| steer Z` | Turn each front wheel around its local vertical axis. |
| `FL/FR/RL/RR \| wheel roll X` | Spin the wheel in local X. Positive X rolls toward −Y. |
| `Left/Right \| door hinge` | Rotate the chosen door around local X by about +73°. |
| `Left/Right \| headlamp X` | Rotate each headlamp from 0° to −41° on local X. |
| `Engine cover \| hinge X` | Rotate local X to expose the engine bay. |

Suspension controls provide poseable hub travel. The door and lamp pivots are intended for cinematic posing and animation.

## Rights, attribution and dependencies

The geometry, procedural materials and pose controls are original YUB project work. YUB may use and modify this asset in its productions. The master has no third-party mesh or texture dependencies. Vehicle names and marks identify the depicted vehicles. Reference photos were used for visual study and are absent from the master.

Visual references include [LP400 dimensions and technical specifications](https://www.lambocars.com/countach-lp400-specs-performance/) and [1975 Periscopio reference photography](https://silodrome.com/lamborghini-countach-lp400-periscopio/).

The downloadable [c_m_p LP400](https://sketchfab.com/3d-models/lp400-342616b0ab1f4649a0afa032c63b8cf9) was excluded because its description prohibits commercial use and identifies its engine as an approximation. No donor geometry was imported.

The build uses Blender and the repository's shared YUB surface helpers and pose utilities. The warehouse renders use the existing Poly Haven CC0 concrete maps and Open Sans under Apache 2.0. The master opens independently of the build and render scripts.

## Verify, rebuild and render

Run these commands from the repository root.

```sh
mkdir -p out
(cd assets/vehicles/lamborghini-countach && sha256sum -c MASTER.sha256)
blender -b --python-exit-code 42 -P assets/vehicles/lamborghini-countach/asset.py -- out/lamborghini-countach.blend
bash assets/materials/fetch-cinematic-textures.sh out/asset-cache warehouse
blender -b --python-exit-code 42 -P assets/vehicles/road_car_showcase.py -- \
  lamborghini-countach out/asset-cache out/road-car-stills
blender -b --python-exit-code 42 -P assets/vehicles/road_car_showcase.py -- \
  motion out/asset-cache out/road-car-frames --width 864 --samples 8
ffmpeg -framerate 24 -i out/road-car-frames/%04d.png -frames:v 120 \
  -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart out/YUB-F1-and-LP400.mp4
```

Use a Cycles build with OpenImageDenoise when rendering. A rebuilt Blender file can serialize differently from the checked-in master.
