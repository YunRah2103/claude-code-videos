# Legacy BlendSwap reference build

This local Blender build reuses ctdabomb’s LFA exterior, glazing, lamps, wheels, brakes and centre-exit exhaust geometry. YUB adapted it to metre scale at the 2.605 m wheelbase, with pearl-white clear coat, modern Cycles shaders, visible projector optics, a simplified modelled cockpit and independent wheel controls. The collection faces −Y on a Z-up grid.

## Source and attribution

- Asset: [Lexus LFA by ctdabomb](https://blendswap.com/blend/11265), originally listed as BlendSwap 71725. [Artist’s project thread](https://blenderartists.org/t/lexus-lfa/596920).
- The supplied ZIP contains `71725 - Lexus LFA - License.html`. It credits ctdabomb under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) and marks the asset as fan art for non-commercial use. The current BlendSwap page labels the model CC BY and links CC BY 4.0 in its metadata. This build records the licence and fan art notice shipped in the ZIP. [BlendSwap fan art guidance](https://blendswap.com/news/52).
- Attribution for sharing within the applicable terms: “2011 Lexus LFA by ctdabomb, BlendSwap asset 71725, CC BY 3.0; Blender adaptation by YUB.” Keep the source link and the original fan art notice with the asset. The licence notice does not establish commercial clearance for Lexus design or marks.
- Exterior scale reference: [Toyota’s LFA technical specifications](https://global.toyota/en/detail/308263). Cockpit reference: [Lexus UK media kit](https://media.lexus.co.uk/lexus-lfa/).
- The master packs the original intake mask. The source studio HDRI and other legacy image references are omitted. Showcase renders use the repository’s pinned Poly Haven CC0 warehouse maps and system Open Sans Bold.

The source ZIP, packed master and renders are kept local for non-commercial preview use. This repository contains the build, rig and render scripts.

## Build and append

Use Blender 4.3.2. From the repository root, place the original archive at `out/lfa-source/Lexus LFA.zip` and run:

```sh
asset=assets/vehicles/lexus-lfa
repo_root="$PWD"
(cd out/lfa-source && sha256sum -c "$repo_root/$asset/SOURCE-ARCHIVE.sha256")
unzip -o "out/lfa-source/Lexus LFA.zip" -d out/lfa-source
(cd out/lfa-source && sha256sum -c "$repo_root/$asset/SOURCE.sha256")
blender -b --disable-autoexec --python-exit-code 42 -P "$asset/asset.py" -- \
  "out/lfa-source/2011_Lexus-LFA Blend_Swap/Lexus_LFA_cycles Blend_Swap.blend" \
  out/blender-assets/lexus-lfa.blend
```

In Blender choose **File → Append → Collection → Lexus LFA | YUB Master** or use the marked collection from an Asset Browser library. The packed master can also be opened directly and needs no external textures. The SHA in `MASTER.sha256` pins the delivered master. Resaving or rebuilding a Blender file can produce different bytes.

| Control | Channel and use |
| --- | --- |
| `LFA \| Placement` | Move and yaw the complete car. |
| `LFA \| Sprung body` | Pitch, roll or heave the body independently of its wheels. |
| `LFA \| FL/FR/RL/RR suspension Z` | Translate each hub on local Z, in metres. This is a posing control for modest wheel travel. |
| `LFA \| FL/FR steer Z` | Rotate the front hubs on local Z. The associated calipers move with the hub. |
| `LFA \| FL/FR/RL/RR roll X` | Rotate the rim, tyre and rotor on local X. Positive X rolls toward −Y. Use a nominal rolling radius of 0.345 m. |

The cockpit is an authored, reference-based approximation. Door shells and body panels are fixed, and the suspension rig provides hub travel without simulated linkages.

## Render

Use a Cycles build with OpenImageDenoise and FFmpeg for encoding. From the repository root:

```sh
asset=assets/vehicles/lexus-lfa
master=out/blender-assets/lexus-lfa.blend
bash assets/materials/fetch-cinematic-textures.sh out/asset-cache warehouse
blender -b --python-exit-code 42 -P "$asset/showcase.py" -- \
  stills "$master" out/asset-cache out/lfa/stills --width 1280 --samples 22
blender -b --python-exit-code 42 -P "$asset/showcase.py" -- \
  motion "$master" out/asset-cache out/lfa/frames --width 768 --samples 6 --fps 24 --step 6
ffmpeg -framerate 4 -i out/lfa/frames/%04d.png -frames:v 120 \
  -vf "tpad=stop_mode=clone:stop_duration=0.5,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1" \
  -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart out/lfa/lexus-lfa-preview.mp4
```

The three stills are `lexus-lfa-front-three-quarter.png`, `lexus-lfa-rear-three-quarter.png`, and `lexus-lfa-cockpit.png`. The silent preview follows a single low camera move in the warehouse. The preview renders a 4 fps set of camera samples and uses motion interpolation to reach 24 fps. For native 24 fps renders, omit `--step` and encode the frame sequence at 24 fps without interpolation.
