# YUB 006 — Ferrari F40: The Million-Pound Frenzy

The short uses the [checksum-pinned F40 master](../../assets/vehicles/ferrari-f40/README.md) and the existing warehouse, automotive lighting and coastal road. The reworked factory and trade desk use the reusable [period motor sales set](../../assets/environments/period_motor_sales/stage.py). Linked collection instances preserve the original Ferrari geometry and materials. The factory and sale are cinematic reconstructions. The F40 model was adapted from Mahan Rasouli under CC BY 4.0.

The native production workflow renders the base picture and caches the single Gemini Orus take. To revise the factory or desk, render frames 91–210, 211–360 and 421–510 with `picture.py --step 3`. Run `inserts.py <frames> <insert-directory>` to interpolate each shot without blending across cuts. The final workflow combines both inserts, the native footage, the existing Orus take and the supplied music. It adds the embedded captions and `yub_cars` watermark and verifies the 666-frame, 1080 × 1920 H.264 master and its stereo audio.

Each mastering run accepts the production inputs through a one-use encrypted transfer and invokes the shared `yub-master` action for the exact output. The action packages `Yub-006-Ferrari-F40.mp4` with `production.json` and verifies the downloadable artifact using the publishing reader. Run the same workflow for subsequent audio or visual revisions. Publishing is a separate owner-approved step.

## Presenter edition

The presenter edition uses the [permanent YUB presenter](../../assets/characters/yub-presenter/README.md) for seven new Cycles pickups. He walks into the same warehouse as the price reveal, leans into the side window, points along the factory lane, lifts the allocation sheet, answers the sales phone, reacts to Mansell's reported sale, and steps clear as the F40 pulls away. The master keeps the checked Gemini Orus soundtrack, music and effects byte-for-byte and retains the original road sequence for the final line.

The presenter workflow renders the pickups in parallel. The edit checks the SHA-256 of the pinned picture revision, replaces the seven matching frame ranges, and validates the 666-frame portrait export and unchanged AAC packets. The existing YUB mastering action packages the MP4 and `production.json` and verifies the download without calling Zernio publishing.

## Rev A

The source is the reusable `assets/characters/yub-presenter/yub-presenter.blend`
collection, adapted from the Phantom Syntopia 3D host and the Main Guy wardrobe.
Rev A applies a continuous lower-jaw deformation, lip shapes, gaze and eyelid
controls to this collection at shot load. The same setup adds the embroidered
LTN cap, tucks the hair under its crown, softens the glasses reflections and
animates a friendly expression alongside the speech. The blocking reuses the
existing wrist targets for the cabin, paperwork and telephone action.
The Ferrari geometry and materials come from the checksum-pinned F40 master.

`reva_sound.py` takes the cached Gemini Orus WAV, aligns the phones, tightens the
pauses and applies the same 0.96 tempo to the voice and lip timing. `reva_picture.py`
renders the updated blocking and the moving car inserts using those facial cues.
`reva_edit.py` assembles 753 frames, mixes the supplied music over the existing
effects and fades the music over the final two seconds. The Rev A workflow uses
the standard YUB master-packaging and archive verification action.

## Rev B

The presenter retains the LTN cap and glasses with a hairless clay-style face.
Oval eyes, simple blinks and a drawn smile replace the anatomical eye and mouth
details. The mouth still follows the original speech cues.

Each 30 fps frame is rendered individually. Mastering checks for adjacent
duplicate frames and verifies that the AAC packets match the approved Rev A mix.
The original F40 master, shot timing and edit are reused.

## Rev C

The presenter uses a rebuilt miniature model fitted to the existing animation
controls. The new sculpt includes a soft-square head, slim frames, a boxy tee,
relaxed-fit jeans, shaped sneakers and simple hands under the LTN cap. Studio
light and the original speech cues drive the new hairless character.

The workflow rerenders the presenter shots at full temporal resolution and
reuses the matching 30 fps Ferrari and desk inserts from Rev B.
