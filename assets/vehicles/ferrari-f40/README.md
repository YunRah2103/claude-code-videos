# 1987 Ferrari F40

`ferrari-f40.blend` is the YUB master. It contains the road-car body, detailed twin-turbo V8 and intercoolers, cockpit, Speedline wheels, brakes, opening rear clamshell and independently controlled pop-up headlamps. The Rosso Corsa lacquer, cast wheels, charcoal dashboard, red cloth seats and glass use the same material-building utilities as the Porsche 959. All vehicle textures are packed.

## Import and pose

Open or append with Blender 4.3.2 or newer. In Blender use **File → Append**, open `ferrari-f40.blend`, enter **Collection** and select **Ferrari F40 | YUB Master**. The collection is also marked for the Asset Browser. The model uses metres, with its nose along −Y, ground at Z = 0 and a 2.45 m wheelbase.

| Control | Use |
| --- | --- |
| `F40 | Placement` | Move or yaw the entire car. Its `headlamp_L` and `headlamp_R` properties run from 0 (stowed) to 1 (raised and illuminated). |
| `F40 | Sprung body` | Pose body pitch, roll and heave independently of the wheels. |
| `F40 | FL/FR/RL/RR suspension Z` | Offset each hub vertically in metres. |
| `F40 | FL/FR/RL/RR steer Z` | Turn the front hubs on local Z. Each caliper follows its hub. |
| `F40 | FL/FR/RL/RR roll X` | Spin the tyre, rim and brake disc on local X. Positive X rolls toward −Y. Use approximately .30 m front and .32 m rear rolling radius. |
| `F40 | Rear clamshell X` | Rotate on local X to expose the engine bay. The engine still uses 57°. |

The suspension controls provide poseable hub travel for cinematography. Chassis mounts retain their original geometry.

## Source, attribution and verification

Based on [1987 - Ferrari F40 | Rigged](https://sketchfab.com/3d-models/1987-ferrari-f40-rigged-7a2befbe25b7437594b9d7b988f67312) by [Mahan Rasouli](https://mahanrasouli.com/), licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Credit Mahan Rasouli and link the licence when distributing the asset or media using it. YUB changes include metre-scale normalization, PBR tuning and Rosso Corsa paint, glazing, independent wheel and suspension controls, rear clamshell control, pop-up hinge drivers and halogen beams.

The [pinned GitHub mirror](https://github.com/Janhri03/interactive-ferrari-f40/tree/08a93c5b37a8d2955a3c1c838e71dc7e55c07d12/assets/f40) preserves the original export and [its licence notice](SOURCE-LICENSE.txt). The notice agrees with the export's embedded author, source and CC BY 4.0 fields. The original Sketchfab URL returned 404 during production. The model scale uses the published 96.46-inch wheelbase and the engine close-up shows the original source geometry. [MoMA F40 technical sheet](https://assets.moma.org/documents/moma_catalogue_411_300063104.pdf)

From the repository root, verify the checked-in master with:

```sh
(cd assets/vehicles/ferrari-f40 && sha256sum -c MASTER.sha256)
```

To rebuild from the exact export with Blender 4.3.2:

```sh
git init out/f40-source
git -C out/f40-source fetch --depth=1 https://github.com/Janhri03/interactive-ferrari-f40.git 08a93c5b37a8d2955a3c1c838e71dc7e55c07d12
git -C out/f40-source checkout --detach FETCH_HEAD
(cd out/f40-source/assets/f40 && sha256sum -c ../../../../assets/vehicles/ferrari-f40/source.sha256)
blender -b --python-exit-code 42 -P assets/vehicles/ferrari-f40/asset.py -- \
  out/f40-source/assets/f40/scene.gltf out/blender-assets/ferrari-f40.blend
```

`source.sha256` pins the glTF, binary geometry, textures and author notice. `MASTER.sha256` pins the delivered .blend. A fresh Blender save can serialize the same asset differently.

## Render the stills and paired sequence

Use a Cycles build with OpenImageDenoise. Use the original Porsche 959 asset loader, concrete texture lock, warehouse light rig, camera utility and AgX transform. The showcase reduces exposure slightly and adds neutral strips to retain the red lacquer and silver paint in the same shot. The Porsche's source is retrieved separately under its original licence.

```sh
bash assets/materials/fetch-cinematic-textures.sh out/asset-cache warehouse
bash assets/vehicles/porsche_959/fetch.sh out/asset-cache

blender -b --python-exit-code 42 -P assets/vehicles/ferrari-f40/showcase.py -- \
  stills out/asset-cache out/f40/stills --width 1600 --samples 28

blender -b --python-exit-code 42 -P assets/vehicles/ferrari-f40/showcase.py -- \
  motion out/asset-cache out/f40/frames --width 960 --samples 8 --fps 24

ffmpeg -framerate 24 -i out/f40/frames/%04d.png -frames:v 120 \
  -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart out/f40/Ferrari-F40-and-Porsche-959.mp4
```

The stills cover the front three-quarter, rear three-quarter, profile, raised lamps, cockpit and engine bay. The pair is a landscape dolly shot with both cars stationary and the F40 lights rising during the move.
