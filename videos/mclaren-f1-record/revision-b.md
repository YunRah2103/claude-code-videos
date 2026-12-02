# YUB 007 — Revision B

Revision B preserves the existing Wire Wheels Club XP5 vehicle, the wheel/steering/suspension rig, the continuous cached Orus take and the 624-frame, 20.8-second storyline. It adds separate render and finishing entry points; the original production remains reproducible.

## Review gates

Three 24-frame, native 30 FPS opening studies compare a moving roadside flyby, a low front tracking shot and rear pursuit. The flyby was selected because its front-to-side-to-rear reveal develops within the first second, while the two tracking alternatives retain essentially one composition. Its first-frame camera was subsequently tightened to establish the car more clearly. The tachometer follows the vehicle establishment at 2.0 seconds.

Review the complete first-five-second preview before launching the native full-resolution render. Review every shot, then check the exact delivered encode, with its own decoded-frame hashes and audio true peak. File checks alone do not constitute visual or listening approval.

## Reproduction

Use the official Blender 4.3.2 build with OpenImageDenoise support. Build the unchanged source master and converted CC0 crew as documented in the episode README. Fetch the existing checksum-pinned Poly Haven maps into `out/asset-cache`.

```sh
blender -b -t 8 --python-exit-code 42 -P videos/mclaren-f1-record/film_revb.py -- --crew out/crew.glb --shot 0 --width 1080 --samples 32 --out out/revb/frames
python3 videos/mclaren-f1-record/edit_revb.py finish out/revb/picture.mp4 out/speech/orus-raw.wav out/Yub-007-McLaren-F1-RevB.mp4
python3 videos/mclaren-f1-record/qa.py out/Yub-007-McLaren-F1-RevB.mp4 out/revb/qa.json
```

`film_revb.py` supports all existing segment and opening-variant arguments. `stage_revb.py` adds seeded mixed woodland, photographic asphalt, uneven vegetation, steel barriers, aerial perspective and practical workshop dressing. Engineer work clothes and rear-facing heads replace helmets; the driver retains a helmet with casual blue clothing. No YUB presenter is used.

`edit_revb.py` retains the Orus recording, enlarges mobile-safe type, animates speed milestones, holds the 240.1 MPH / WORLD RECORD / 1998 reveal through the closing narration, raises the original score and expands the original synthesized V12 harmonic range. The sound is an authored reconstruction, not an archival recording of XP5.

## Historical scope

The workshop is illustrative, and the edit compresses the driving run. The concluding 240.1 MPH is the two-way average; approximately 243 MPH was the peak. The source road-car model is retained with the existing dark metallic green XP5 configuration. It is not a newly surveyed model of the prototype.

## Delivery

The revision must pass the shared `yub-master` packaging and Zernio artifact-reader verification. Retain the artifact ID, source commit, MP4 SHA-256, exact `production.json`, first-five-second review and comparison stills. Publication remains pending owner approval.
