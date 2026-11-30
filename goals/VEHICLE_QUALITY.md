# YUB vehicle master quality goal

**Status: Both vehicle sources resolved.**

## Completion criteria

- Compare the real 1994 McLaren F1 road car and original narrow-body Countach LP400 Periscopio with the approved Porsche 959 and Ferrari F40 renders. Use comparable light, lenses and framing, and include paint reflections, side profiles, wheel arches and glass fit in the review.
- Verify front, rear, cockpit and open engine-bay renders for each candidate. Confirm the F1's centre driving position, three seats, BMW V12 and gold lining. Confirm the LP400's period cockpit and longitudinal Lamborghini V12.
- Verify wheel spin, steering and suspension travel on both. Inspect door and lamp travel wherever the source topology supports it.
- Record author, licence and source SHA-256. Keep third-party source or packed derivatives out of the public repository where the licence restricts redistribution. Use the Porsche-style checksum-verified local build in that case.
- Replace each master only after its review. Deliver six final stills and the five-second paired MP4 on branch `ccr-e1faef6c-0xpkp7`. Keep the work free and private from social publishing.

## Source audit on 29 November 2026

- **McLaren F1:** Luis Lara's [free 1994 McLaren F1](https://wirewheelsclub.com/models/1994-mclaren-f1/) is the strongest identified author-supplied candidate. The linked Drive archive contained a Ford Mustang. The other mirror was inaccessible in the execution environment. The Wire Wheels Club licence permits rendering and restricts source redistribution. Two Ddiaz Design alternatives name Need for Speed Mobile and Forza Motorsport 4 as their sources, respectively, so their uploader-applied labels do not establish rights from the game asset owners.
- **Countach LP400:** Obtained [Chrisaelus's CC BY 4.0 download](https://sketchfab.com/3d-models/lamborghini-countach-lp400-cef185a8cd654827b5831f8cbff04ae2) from the [public Objaverse archive](https://huggingface.co/datasets/allenai/objaverse/blob/main/glbs/000-028/cef185a8cd654827b5831f8cbff04ae2.glb). SHA-256 `4328a80d5a840695a5a92e8acb4227e8a76951be7781801e1cc9ed4e5c901bde`. Imported in Blender and inspected front and rear renders and two cutaways. The cockpit has minimal detail and the engine area has an enclosing shell without a visible V12 when exposed. The new master uses this shell and replaces the cockpit and engine detail.
- Before the McLaren upload, both checked-in masters were the studies at `ce4bb807614c3265956f9a0de064ebf9198e99d4`. Neither study passed that earlier visual review.

## McLaren source resolved

The user supplied the correct free Wire Wheels Club ZIP. Verified the archive and FBX, built a private master and set up the approved warehouse camera and lighting. The inspection covered the silver body, three-seat cockpit, BMW V12, gold foil, doors and deck. The build recipe remains in the vehicle folder alongside the original study.

## Countach master

The new LP400 reuses Chrisaelus’s CC BY 4.0 exterior. YUB modelled the tobacco cockpit and visible V12 assembly, separated the body panels, and rigged the scissor doors, lamps, engine lid and independent wheel controls. The source lock and rebuild commands are in the [vehicle folder](../assets/vehicles/lamborghini-countach/). The engine and cabin include hand-authored visual approximations.
