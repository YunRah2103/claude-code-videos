# YUB 008 CLR — Revision B

Visual revision only. Original audio, narration script, shot order, source URLs, selected source time ranges, duration and output cadence are preserved. No new TTS generation, music generation, footage acquisition, publication or scheduling.

## Approved base

Original master: `out/clr-1999/YUB_008_Mercedes_CLR_The_Car_That_Flew.mp4`, SHA256 `7116bc54033252c8a91e29de5247afc40d9e64f49e7b82082112e9c5e263d387`. Saved original file ID `libfile_fcec705cbe6081919891397971f11a72`.

The complete original AAC track is copied directly into Revision B with `-c:a copy`. Expected AAC packet-payload SHA256: `428ff268d4e8db39d75c154c2e164f4a1f5aa87bcbf2bf11a8f6698453e5aed8`. This preserves the approved voice, music, engines and complete mix, not just the same narration recording. New captions follow the original approved timing.

## Visual changes

- Replaced the padded header/footer layout with full-height photographic compositions.
- Full-screen, source-aware moving crops for racing and garage material; portrait photographs get gentle camera pushes.
- All three flight passages retain the entire source frame in a softly integrated wide layer, preserving the vehicle and barriers. Surroundings use moving archival photographic details, not empty black boxes or generic Gaussian blur.
- Caption phrases enter the footage with restrained settling motion, substantially larger type and selective amber emphasis. No separate static headline panel, logo or outro.
- One physical archival photo composition adds layered depth; same historical photograph and chronology as the approved cut.
- The aerodynamic passage adds an original animated 2D pitch/airflow/lift illustration over the existing sources. It is qualitative and labelled illustrative, not measured CFD or an exact car model.
- Brief photographic dissolves at composition changes preserve the original timeline. No optical flow interpolation, glitch transitions or new sound effects.
- A re-typeset, dated authentic period press headline provides an archival layer at 24.20–26.35s. It is explicitly labelled re-typeset, not presented as an original newspaper scan.

## Reproduce

Reuse the exact media paths documented in HANDOFF.md and SOURCES.md. Existing `edit-plan.json` is read unchanged. Revision B requires the approved original MP4 for its audio; there is no route that regenerates or remixes it.

```sh
python videos/mercedes-clr-1999/revision_b.py out/clr-1999 --preview --stills
python videos/mercedes-clr-1999/revision_b.py out/clr-1999 --preview
python videos/mercedes-clr-1999/revision_b.py out/clr-1999
```

Native output: `out/clr-1999/revision-b/YUB_008_Mercedes_CLR_Revision_B.mp4`. 1080×1920, 60fps, 1722 frames / 28.7s, H.264/yuv420p with copied approved AAC. Original archival motion remains 25fps; image transforms, captions and illustrations are evaluated at 60fps. Preview retains 60fps at 540×960. Source images are resampled for display without invented HD detail or sharpening.

Dependencies: existing Python/Pillow/numpy, FFmpeg/FFprobe and installed Nimbus Sans fonts. No Blender, new services, downloads or paid tools.

## Review and publication

Visual review used full-film contact sheets, motion-sequence samples around reframing/flight/diagram transitions, metadata and complete decoding. Exact audio preservation is verified with elementary-stream hashing and packet timestamps. No claim of a new subjective listening review is needed; the audio is the owner's approved original. No real-time audiovisual watching capability is claimed.

No public publishing or scheduling is authorized. Existing broadcast/photo reuse restrictions remain in force. The owner must approve the revised MP4. Stop after delivery and await feedback.
