# YUB reusable cinematic assets

Check these collections and source loaders before building a vehicle or set. The approved Porsche test is the reference for materials, grade, detail and camera treatment.

| Path | Reusable asset |
| --- | --- |
| [vehicles/ferrari-f40](vehicles/ferrari-f40/) | Packed 1987 F40 master in Rosso Corsa with wheel, suspension, clamshell and pop-up lamp controls |
| [vehicles/bugatti-veyron](vehicles/bugatti-veyron/) | Two-tone Veyron 16.4 coupé with a packed cockpit, poseable doors and independent wheel and suspension controls |
| [vehicles/lexus-lfa](vehicles/lexus-lfa/) | Pearl-white Lexus LFA with a local royalty-free source for rendered productions, cockpit and independent hub controls |
| [vehicles/mercedes-clk-gtr](vehicles/mercedes-clk-gtr/) | Silver CLK GTR road coupé with a tartan cockpit and independent wheel and suspension controls |
| [vehicles/mclaren-f1](vehicles/mclaren-f1/) | Checksum-verified local build of Luis Lara’s 1994 road car with silver PBR materials, cabin, V12 bay and independent controls |
| [vehicles/lamborghini-countach](vehicles/lamborghini-countach/) | Yellow LP400 Periscopio with a licensed exterior, authored tobacco cockpit and V12, and independent wheel and body controls |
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

Vehicle assets that permit redistribution can include a packed Blender master under their documented terms. Restricted vehicle geometry is fetched and cached locally. Authored reusable assets live here as Blender Python builders. Set textures are retrieved from their CC0 source with pinned hashes. Keep Blender downloads and render caches in `out/`.

## Licences and provenance

- Luis Lara's [1987 Porsche 959](https://wirewheelsclub.com/models/1987-porsche-959/), free May 2021 FBX version, is covered by the [Wire Wheels Club licence](https://wirewheelsclub.com/license/). It permits use in renders and restricts redistribution of original or modified source assets. See the vehicle README for exact archive and FBX hashes.
- [Concrete Floor Worn 001](https://polyhaven.com/a/concrete_floor_worn_001), [Asphalt Track](https://polyhaven.com/a/asphalt_track) and [Walnut Veneer](https://polyhaven.com/a/walnut_veneer) are [Poly Haven CC0](https://polyhaven.com/license) maps. The checksum-verified 2K diffuse, normal and roughness files are pinned in `materials/fetch-cinematic-textures.sh`.
- Typography uses Open Sans from the OS font package. The installed version is Apache 2.0.
- YUB set geometry, materials, movements, paperwork, sound design and music were authored for the production.
