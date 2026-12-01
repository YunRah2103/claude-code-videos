# YUB 007 — McLaren F1 record

The production uses the private Wire Wheels Club McLaren master, a reusable dark metallic green XP5 configuration and the shared YUB Blender materials, lighting, camera and publishing infrastructure.

## Narration and timing

The single continuous Orus take is 20.08 seconds. Run 46738899397 produced narration artifact 15536996844. Measured line ranges are in `narration.json`. The phonetic alignment spelling for limiter affects alignment only. It does not change the spoken recording. The finished timeline contains 624 native 30 FPS frames, or 20.8 seconds.

## Sources and reusable assets

Build the private model using `assets/vehicles/mclaren-f1/README.md`. Apply `assets/vehicles/mclaren-f1/xp5.py` in an independently loaded scene to create the green paint configuration. The silver master is preserved. Restricted source geometry is downloaded directly from its author during production.

The track, forest and illustrative engineering workshop are under `assets/environments/automotive-test-track/`. The CC0 helmeted character conversion is under `assets/characters/pit-crew/`. Author URL, licence and checksum are recorded there. The renderer adds seated driving IK, hand controls, finger grip, gear-lever reach and workshop actions.

## Render

Run the following from the repository root, using the pinned official Blender 4.3.2 build.

```sh
blender -b -t 6 --python-exit-code 42 -P videos/mclaren-f1-record/film.py -- --shot 0 --width 1080 --samples 24 --out out/frames
```

`SHOTS` defines contiguous frame ranges and camera sequences. `--first` and `--last` select a native-frame segment. The end frame is exclusive. Use `--width 270 --samples 12` for storyboard review. `--opening-variant 1`, `2` and `3` select roadside, front-tracking and rear-pursuit opening studies.

The master workflow renders independent native-frame segments, assembles them, reuses the cached speech, generates the original V12 sound design and score, applies captions and sends the finished MP4 through the shared `yub-master` action. `qa.py` checks the exact exported file. Social publication is a separate approval step.

## Historical treatment

The video is labelled a cinematic reconstruction. Workshop activity illustrates the engineering decision. Editing compresses elapsed driving time between milestones. The record graphic uses the approximately 240.1 mph two-way average. Approximately 243 mph was the peak.

- https://www.youtube.com/watch?v=93CjrQDC0Ic
- https://www.hagerty.co.uk/articles/freeze-frame-the-240mph-mclaren/
- https://www.carscoops.com/2017/01/how-mclaren-f1-became-worlds-fastest/

`publishing.json` contains the requested TikTok caption, YouTube title, sources, asset attribution and reconstruction disclosure. `quality-review.md` records the preview comparison and corrections.
