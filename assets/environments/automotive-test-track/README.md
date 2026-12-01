# Automotive proving ground

Import `stage.py` and call `build(length=500)` in an empty Blender collection. Dimensions use metres. Travel follows negative Y. The road surface is at −0.015 m. The set includes procedural asphalt, road markings, safety rails and instanced evergreen geometry reused from the coastal-road library.

`videos/mclaren-f1-record/film.py` places a track segment around each shot's global trajectory. This keeps scenes reusable without generating the entire proving ground. Vehicle travel, wheel rotation, suspension heave and tracking cameras are evaluated at native 30 FPS.

The environment module's `workshop(path, crew_factory)` builder creates a reusable illustrative automotive engineering bay with a concrete floor, walls, ceiling, workshop lighting, workbench, period laptop and diagnostic cabinets. It accepts the converted licensed crew character. The workshop is an illustrative reconstruction.

Use the pinned official Blender 4.3.2 build for OpenImageDenoise support. The production renderer defaults to native 1080 × 1920. Set `--width 270 --samples 12` for inexpensive storyboard review. The original `opening.py` remains available for separate camera experiments.
