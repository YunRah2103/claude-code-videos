# YUB 005 · Porsche 959 Paris–Dakar

A 23-second cinematic reconstruction. The opening shows the 959 at speed. The 1985 retirement, 1986 return and 1–2–6 finish read as separate beats with the sound muted. The music drops under the last line.

The film uses the exact [YUB 004 Porsche 959 model and rig](../../assets/vehicles/porsche_959/README.md), the [cinematic materials](../../assets/materials/yub_cinematic.py), the [AgX grade and camera presets](../../assets/lighting/yub_cinematic.py), and the [cinematic engine and percussion synthesis](../porsche-959-cinematic/audio.py). The [rally variant](../../assets/vehicles/porsche_959/variants/dakar.py) adds sidewall, ride height, alternate paint, lamps and gravel flaps. The [Dakar stage](../../assets/environments/dakar/stage.py) builds dune terrain, compacted tracks, a service shelter and lit sand clouds. The livery is sponsor-free and period-inspired. Meshes from the source model remain in the licensed local cache.

## Preview and master

Use Blender 4.3.2 with OpenImageDenoise. From the repository root:

```sh
bash assets/vehicles/porsche_959/fetch.sh out/assets
blender -b --python-exit-code 42 -P videos/porsche-959-dakar/picture.py -- \
  --model out/assets/87_porsche_959_WWC.fbx --out out/dakar-preview --scale 38 \
  --stills 1 53 135 228 320 405 501 674
```

The [Actions workflow](../../.github/workflows/yub-porsche-959-dakar.yml) uses one cacheable Orus take through the shared Gemini integration. It conforms the narration, mixes the soundtrack, renders 690 native Blender frames, encodes the titled master and uses the shared master action to verify its MP4 and publishing manifest. The workflow has no scheduling step.

Historical references from Porsche Newsroom are [the 911 Dakar history](https://newsroom.porsche.com/en/press-kits/911-Dakar/The-history.html), [the Paris–Dakar car's recommissioning](https://newsroom.porsche.com/en/2023/history/porsche-959-paris-dakar-recommissioning-restoration-fair-retro-classics-31125.html) and [Porsche turbo motorsport history](https://newsroom.porsche.com/en/press-kits/50-years-porsche-turbo/Porsche-and-turbo-technology-in-motorsport--from-pioneer-to-world-champion.html).
