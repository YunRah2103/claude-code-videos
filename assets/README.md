# YUB reusable cinematic assets

Check these collections and source loaders before building a vehicle or set. The approved Porsche test is the reference for materials, grade, detail and camera treatment.

| Path | Reusable asset |
| --- | --- |
| [vehicles/porsche_959](vehicles/porsche_959/) | Licensed 1987 vehicle source lock, exact approved shaders and controls for wheel spin, steering, suspension and body placement |
| [vehicles/porsche_959/variants/dakar.py](vehicles/porsche_959/variants/dakar.py) | Dakar stance, taller tyre sidewalls, period-inspired paint and rally equipment for the approved 959 rig |
| [environments/dakar](environments/dakar/) | Dune terrain, compacted tracks, desert daylight, service shelter and sand wake |
| [environments/customs_warehouse](environments/customs_warehouse/) | Approved industrial bay, practical lights, phototextured floor and set dressing |
| [environments/government_office](environments/government_office/) | Window-lit office, walnut desk and paperwork insert controls |
| [environments/coastal_road](environments/coastal_road/) | Two-lane asphalt, galvanized barriers, terrain and dusk lighting |
| [materials](materials/) | Approved Principled materials, modeling utilities and pinned CC0 PBR maps |
| [lighting](lighting/) | AgX grade, camera aperture defaults, atmospheric bay haze and dusk world |
| [characters](characters/) | Adult-scale, low-contrast inspection officer and restrained background walk controls |
| [props](props/) | Approved barrier arm, inspection desk, red ink stamp and document set |

The vehicle geometry is fetched from its author's licensed distribution and cached locally. Authored reusable assets live here as Blender Python builders. RGB, normal and roughness maps are downloaded from their CC0 source with pinned hashes; no third-party geometry, Blender downloads, media masters or render caches belong in Git.

## Licences and provenance

- Luis Lara's [1987 Porsche 959](https://wirewheelsclub.com/models/1987-porsche-959/), free May 2021 FBX version, is covered by the [Wire Wheels Club licence](https://wirewheelsclub.com/license/). It permits use in renders and restricts redistribution of original or modified source assets. See the vehicle README for exact archive and FBX hashes.
- [Concrete Floor Worn 001](https://polyhaven.com/a/concrete_floor_worn_001), [Asphalt Track](https://polyhaven.com/a/asphalt_track) and [Walnut Veneer](https://polyhaven.com/a/walnut_veneer) are [Poly Haven CC0](https://polyhaven.com/license) maps. The checksum-verified 2K diffuse, normal and roughness files are pinned in `materials/fetch-cinematic-textures.sh`.
- Typography uses Open Sans from the OS font package. The installed version is Apache 2.0.
- YUB set geometry, materials, movements, paperwork, sound design and music were authored for the production.
