# Bugatti Veyron 16.4

`bugatti-veyron.blend` is the YUB master for the original 16.4 coupé. The Blue M and Black Blue M paint follows [Bugatti’s traditional blue duotone](https://newsroom.bugatti.com/press-releases/from-dream-to-reality-veyron-siblings-transformed). Separate windshield, side glass and lamp lenses use angle-dependent reflections. The source includes the horseshoe grille, projector headlamps, four round rear lamps, exposed engine details, alloy wheels and separate disc and caliper geometry. The master adds a Havanna-inspired cabin with leather seats and door cards, a five-dial instrument cluster and a brushed centre console.

## Import and pose

Use Blender 4.3.2 or newer. Go to **File → Append**, select `bugatti-veyron.blend`, enter **Collection**, and append **Bugatti Veyron 16.4 | YUB Master**. You can also import the marked collection from the Asset Browser. The master packs its source images. It uses metres, with the nose along −Y, the tyre contact patch at Z = 0 and a 2.710 m wheelbase from the [Bugatti factory brochure](https://www.flat69.fr/documentation-bugatti-lyon/brochures/1641104.pdf#page=10).

| Control | Pose |
| --- | --- |
| `Veyron \| Placement` | Place or animate the whole vehicle. |
| `Veyron \| Sprung body` | Pose body pitch, roll and heave independently of the wheels. |
| `Veyron \| FL/FR/RL/RR travel Z` | Offset each hub vertically from its starting position. Use small offsets such as ±0.035 m. |
| `Veyron \| FL/FR hub` | Turn the front wheels on local Z. Calipers follow the hubs. |
| `Veyron \| FL/FR/RL/RR roll X` | Spin tyres, rims and discs. Positive X rolls forward. Use a nominal 0.35 m rolling radius. |
| `Veyron \| L/R door hinge Z` | Swing the doors outward. Use negative Z on the left and positive Z on the right. The cockpit camera uses −62° on the left. |

## Source and verification

[Bugatti Veyron 16.4](https://sketchfab.com/3d-models/bugatti-veyron-164-f5e9b76a11604276aacd468c8332f4ea) by **Abdul.Hannan** is licensed under **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**. Include the author, original model link, licence link and adaptation credit when sharing the model or renders. See [SOURCE-LICENSE.txt](SOURCE-LICENSE.txt) for the provenance and changes.

From the repository root, verify the shipped master or rebuild from the pinned source:

```bash
vehicle=assets/vehicles/bugatti-veyron
(cd "$vehicle" && sha256sum -c MASTER.sha256)

mkdir -p out/veyron-source
curl -fL --retry 2 \
  'https://huggingface.co/datasets/allenai/objaverse/resolve/556637099bf4fa79ea7b239d0d9c328b8a2e9ac8/glbs/000-040/f5e9b76a11604276aacd468c8332f4ea.glb' \
  -o out/veyron-source/veyron.glb
blender -b --python-exit-code 42 -P "$vehicle/asset.py" -- \
  out/veyron-source/veyron.glb out/veyron-source/bugatti-veyron.blend
```

The builder enforces `SOURCE.sha256`. A fresh Blender save can serialize the same model differently. The archived GLB is downloaded separately and the packed master contains the images used by the vehicle.

## Render the showcase

Run with a Blender build that includes Cycles and OpenImageDenoise and an installed Open Sans Bold font. The showcase uses the shared AgX grade, camera, lighting and warehouse, plus the checksum-locked [Poly Haven CC0 concrete maps](https://polyhaven.com/a/concrete_floor_worn_001). Open Sans is under Apache 2.0 and is used by the stage signage.

```bash
vehicle=assets/vehicles/bugatti-veyron
bash assets/materials/fetch-cinematic-textures.sh out/asset-cache warehouse
blender -b --python-exit-code 42 -P "$vehicle/showcase.py" -- \
  stills out/asset-cache out/veyron/stills --width 1600 --samples 36
blender -b --python-exit-code 42 -P "$vehicle/showcase.py" -- \
  motion out/asset-cache out/veyron/frames --width 960 --samples 10
ffmpeg -framerate 24 -start_number 1 -i out/veyron/frames/%04d.png \
  -frames:v 120 -an -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart \
  out/veyron/YUB-Bugatti-Veyron-16.4-Preview.mp4
```

The three stills cover the front and rear three-quarter views and the cockpit through the open driver's door. The silent preview is a five-second dolly around the nose.

## Limitations

The source supplies the exterior, doors, front storage and visible engine-bay surfaces. The new cockpit approximates the production layout and detailing for the showcase. Wheel travel is for posing, with implied suspension linkage. The spoiler and front luggage lid stay in their source export poses.
