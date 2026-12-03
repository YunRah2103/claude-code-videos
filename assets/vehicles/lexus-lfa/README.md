# Lexus LFA road master

The YUB road master uses the [Lexus LFA by Seatla Morake](https://www.blendkit.com/asset-gallery-detail/fa80fa1b-d29d-4c21-a617-7648c259ac5c/) from Blendkit. YUB added pearl-white paint, separate lamp and window finishes, fixed calipers, wheel controls and an interior based on the [Lexus media kit](https://media.lexus.co.uk/lexus-lfa/). The model uses metres, faces −Y and has a [2.605 m wheelbase](https://global.toyota/en/detail/308263).

## Source and usage

Blendkit lists the source under [Royalty Free](https://www.blendkit.com/docs/licenses/). Its [licence terms, section 5](https://www.blendkit.com/terms-and-conditions-2026/) and [licensing FAQ](https://www.blendkit.com/docs/licenses/licensing-faq/) cover incorporated stills and animation, including commercial renders, and restrict distribution of separable models. Each operator acquires their copy directly from Blendkit. Keep the source and packed master in your local production cache. The stock licence covers the creator's model. Brand and design rights are separate. Credit: “Lexus LFA model by Seatla Morake via Blendkit. Adaptation and cinematography by YUB.”

The [legacy BlendSwap build](LEGACY.md) carries its original non-commercial fan-art notice. Use the Blendkit road master for finished rendered productions.

## Build

Download the free **Lexus LFA** asset, ID `fa80fa1b-d29d-4c21-a617-7648c259ac5c`, through [Blendkit](https://www.blendkit.com/get-blendkit/fa80fa1b-d29d-4c21-a617-7648c259ac5c/). Use its original/native Blender download, revision `0a6ba779-60fd-4dfc-ad70-bb78a127a46b`, and name the downloaded file `out/lfa-source/stock-lfa.blend`. The checksum matches the native download before resaving in Blender. Run the fetch helper to acquire the pinned revision directly under Blendkit’s terms, or place the matching file at that path manually.

```sh
vehicle=assets/vehicles/lexus-lfa
python3 "$vehicle/fetch_road_source.py" out/lfa-source/stock-lfa.blend
blender -b --disable-autoexec --python-exit-code 42 -P "$vehicle/road_master.py" -- \
  out/lfa-source/stock-lfa.blend out/lfa/lexus-lfa-road-master.blend
```

Use Blender 5.0.1. The builder verifies `BLENDKIT-SOURCE.sha256` and packs the source textures. `ROAD-MASTER.sha256` records the render master used for the showcase. Rebuilt Blender files can serialize to different bytes. Append **Collection → Lexus LFA | YUB Master** or use the marked collection from the Asset Browser.

| Control | Use |
| --- | --- |
| `LFA \| Placement` | Move or yaw the whole car. |
| `LFA \| Sprung body` | Pose the body without moving the four hubs. |
| `LFA \| FL/FR/RL/RR suspension Z` | Move each hub vertically in metres. |
| `LFA \| FL/FR steer Z` | Turn the front wheels and calipers. |
| `LFA \| FL/FR/RL/RR roll X` | Rotate rims, tyres and rotors. The calipers stay fixed relative to their hubs. |

The interior is a reference-based approximation. The source supplies the exterior wheels, brakes and lower body. The doors and body panels are fixed and suspension travel is for posing.

## Render

Use a Blender build with Cycles and OpenImageDenoise, Open Sans Bold, and FFmpeg. The warehouse, lighting, grade, cameras and pinned CC0 concrete maps come from the existing YUB pipeline.

```sh
vehicle=assets/vehicles/lexus-lfa
master=out/lfa/lexus-lfa-road-master.blend
bash assets/materials/fetch-cinematic-textures.sh out/asset-cache warehouse
blender -b --python-exit-code 42 -P "$vehicle/showcase.py" -- \
  stills "$master" out/asset-cache out/lfa/stills --width 1440 --samples 22
blender -b --python-exit-code 42 -P "$vehicle/showcase.py" -- \
  motion "$master" out/asset-cache out/lfa/frames --width 896 --samples 6 --step 3
ffmpeg -framerate 8 -i out/lfa/frames/%04d.png -frames:v 120 \
  -vf "tpad=stop_mode=clone:stop_duration=0.5,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1" \
  -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart out/lfa/YUB-Lexus-LFA-Road-Preview.mp4
```

The preview interpolates 8 rendered camera samples per second to 24 fps. For native 24 fps, omit `--step` and encode at 24 fps without the filter.
