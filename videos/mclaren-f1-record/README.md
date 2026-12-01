# YUB 007 — McLaren F1 record

Production is in progress. No final master has been approved or packaged.

The continuous Orus take is 20.08 seconds, generated once through the shared Gemini integration. Run 46738899397 produced narration artifact 15536996844. The measured line ranges are in `narration.json`. Number expansion and the phonetic alignment spelling for limiter affect alignment only. They do not change the spoken recording.

Build the private Wire Wheels Club master using the existing vehicle README. Apply `assets/vehicles/mclaren-f1/xp5.py` to an independently loaded scene to create dark metallic green paint. The silver source master is preserved.

Opening study command, from the repository root

```sh
blender -b -t 6 --python-exit-code 42 -P videos/mclaren-f1-record/opening.py -- --variant 1 --out out/opening1
```

Variants 1, 2 and 3 test a low roadside pass, front tracking and rear pursuit respectively. Every preview frame is rendered separately at 30 FPS. These are camera studies awaiting the tachometer cut, opening typography and sound edit.

A candidate CC0 pit-crew character was downloaded from https://tevy.dev/models/pit-crew/v1/lod0.glb. Source SHA-256 is edf01d4fef326d4ea43dae9ed435ac84a58797a1659286bb201113ec94c14123. The author lists CC0 1.0, a helmet, gloves, 1.83 m height and idle, look-around, walk and wave clips. Its meshopt geometry and Basis textures require conversion before Blender 4.3 import. A local conversion retaining PNG textures was tested successfully. Character appearance, driving pose and workshop animation still need validation.

Historical sources

- https://www.youtube.com/watch?v=93CjrQDC0Ic
- https://www.hagerty.co.uk/articles/freeze-frame-the-240mph-mclaren/
- https://www.carscoops.com/2017/01/how-mclaren-f1-became-worlds-fastest/

Display 240.1 MPH as the two-way average. Approximately 243 MPH is the peak. Include cinematic reconstruction disclosure and Luis Lara / Wire Wheels Club attribution in the description.

Remaining production work includes selecting and refining the opening, workshop and driver action, animated instruments, final animatic, native portrait render, V12 sound design, captions, continuous playback review and shared master-artifact packaging. No production.json or final MP4 exists yet.
