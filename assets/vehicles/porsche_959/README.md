# Porsche 959 · licensed local Blender asset

This loader reconstructs the exact geometry used in the approved preview. It assigns the approved metallic silver clear coat, translucent glazing, leather cabin, rubber tyres, aluminium wheels, brake materials and real lens geometry. The source geometry is metre-scale, with its nose along −Y and Z up. Cosmetic badge decals and the mesh's original baked shadow planes are excluded from the approved look.

The free 1987 Porsche 959 FBX is by Luis Lara · Wire Wheels Club (released 6 May 2021). [Download page](https://wirewheelsclub.com/models/1987-porsche-959/). The [licence](https://wirewheelsclub.com/license/) permits project use and restricts redistribution of source assets. The generated .blend stays local.

| Source | SHA-256 |
| --- | --- |
| `006_porsche_959_wwc.zip` | `2641a7a8630ecfd955e5cc23ee2754126ed61b529fa3c641b8eae663d5283b69` |
| `87_porsche_959_WWC.fbx` | `f5341140a690e6cfe64c9b5e06b9ea17172ac5f454c6566136f39caa9b5e608a` |

From the repo root, with Blender 4.3.2 installed:

```sh
bash assets/vehicles/porsche_959/fetch.sh out/asset-cache
blender -b --python-exit-code 42 -P assets/vehicles/porsche_959/asset.py -- \
  out/asset-cache/87_porsche_959_WWC.fbx out/blender-assets/porsche-959.blend
```

Append the collection **Porsche 959 | Luis Lara · Wire Wheels Club** from this local .blend, or import `car` from `assets.vehicles.porsche_959.asset` in a Blender Python scene. The checked source FBX contains detailed geometry and no armature. The loader adds:

- A metre-scale root and independent sprung body control.
- Four wheel pivots at the measured axle centres. Use positive local X rotation to roll forward along −Y. One metre is approximately `1 / .312` radians of wheel spin.
- Front hubs steer about their local Z axes. Calipers and fasteners follow steering and vertical suspension without spinning with the wheel.
- Independent hub Z offsets for subtle suspension. Glazing, light housings and the cabin are attached to the sprung body.

Add the warehouse or road lights from the [asset index](../../README.md), then render with Blender Cycles and the YUB AgX settings.
