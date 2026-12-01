# Helmeted pit crew

Author source https://tevy.dev/models/pit-crew/

Licence CC0 1.0. Source https://tevy.dev/models/pit-crew/v1/lod0.glb

Source SHA-256 edf01d4fef326d4ea43dae9ed435ac84a58797a1659286bb201113ec94c14123.

The source includes idle, look-around, walk and wave clips. The mesh and texture compression require conversion for Blender 4.3. The `convert.mjs` utility decompresses meshopt geometry and transcodes Basis textures to PNG while preserving materials and animation. It uses glTF Transform, meshoptimizer, sharp and the Three.js Basis transcoder. Run the converter in a Node installation containing those packages and pass input GLB, output GLB, the CommonJS Basis transcoder path and its WASM path in that order.

`videos/mclaren-f1-record/film.py` imports the converted model, removes the source helper sphere and creates a central seated driving pose with IK controls. The workshop reuses the licensed character as an illustrative engineer.
