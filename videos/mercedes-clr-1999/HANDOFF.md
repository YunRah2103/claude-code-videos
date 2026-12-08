# YUB 008 — Mercedes CLR: The Car That Flew

One complete private prototype exported 8 December 2026. No social publication or scheduling. Work stops after delivery for owner feedback.

## Deliverable

Saved master: https://chatgpt.com/library?file_id=libfile_fcec705cbe6081919891397971f11a72&account_id=personal . Persistent file version 0; exact checksum in verification.json.

`out/clr-1999/YUB_008_Mercedes_CLR_The_Car_That_Flew.mp4`: 1080×1920, H.264/yuv420p, 60fps, 28.700s, AAC 48kHz stereo. SHA256, size and measured loudness in verification.json. Local full FFmpeg decode passed. Original archive is 25fps, duplicated onto the 60fps output grid without optical interpolation. Source recordings retain their genuine 360p/480p character; no claim of newly recovered HD detail.

Quality review: whole-film contact sheets at one-second spacing, denser flight/opening samples, caption source alignment, metadata and decode. Three internally playable opening alternatives were exported and visually compared. Broadcast slow-replay opening selected for immediate legibility. Final safety-car cut was caught and removed. NO reliable subjective listening or complete real-time audiovisual watch was possible in this session. Do not claim voice naturalness, pronunciation, headphone/phone listening or full audiovisual QC passed. Take 02 is a provisional editorial choice based on delivery instructions and timing. Owner feedback/listening review remains necessary.

The source review, voice and music artefacts are not public posting approval. Third-party broadcast and Webber photograph permissions remain unverified. Actual URLs, acquisition proofs and precise selected passages are in SOURCES.md and edit-plan.json. The final recommended publication test slot is 17:00 Europe/London on an approved/cleared date, based on owner preference rather than an analytics claim.

## Reproduce / revise

Dependencies: Python, Pillow, numpy, scipy, FFmpeg/FFprobe with libass/libx264, Nimbus Sans fonts from fonts-urw-base35. No Blender, 3D asset work, new downloader, paid service or additional production.

1. Reuse existing Orus recordings from successful https://github.com/YunRah2103/claude-code-videos/actions/runs/48089876849 , artifact ID 16180871605, expires 22 December 2026. Original three-take directions are in narration-takes.json. Existing generated voice/still checkpoint was also saved privately for durability (Library ID libfile_a602de6c2f18819182809bff3817c1cf). Do not regenerate voices for picture-only revisions.
2. Recover the source clips from OWNER-AUTHORED completed S25 jobs #308 and #309 in Remotion-gpt-chat. Use existing `.github/actions/yunex-v4-import` in an Actions job with contents:write, issues:read. Worker-maintenance code must not be modified. The private-review import was https://github.com/YunRah2103/Remotion-gpt-chat/actions/runs/48092225071 ; authenticated source artifact 16182871480 expires after one day, but the draft Releases persist. Original checksums and resolutions in SOURCES.md. #307 failed; do not repeat that 90s request.
3. Keep source MP4s under `out/clr-1999/sources/`, WAVs under `out/clr-1999/voice/`; the selected recording is `02-eyewitness.wav`. Period photos are `webber-warmup-02.jpg`, `webber-warmup-05.jpg`, and `pitlane.jpg`; use URLs/credits in SOURCES.md.
4. Extract the aero freeze with `ffmpeg -ss 7.96 -i out/clr-1999/sources/yunex-v4-309.mp4 -frames:v 1 out/clr-1999/dumbreck-nose-up.jpg`.
5. If the original score is missing, run `python videos/mercedes-clr-1999/music.py out/clr-1999/original-tension-score.wav`.
6. Preview: `python videos/mercedes-clr-1999/edit.py out/clr-1999 --plan videos/mercedes-clr-1999/edit-plan.json --preview`.
7. Native export: same command without --preview. Speech is never accelerated. Original engine/broadcast audio follows its source cuts with narration-driven ducking. The score is original YUB music. No fake engine sound is described as authentic.
8. Run `python videos/mercedes-clr-1999/qa.py <master.mp4>` and `python -m publishing.zernio.manifest videos/mercedes-clr-1999/publishing.json <master.mp4> out/clr-1999/production.json`. Preserve all review limitations when updating verification.json. A standalone local production manifest exists; no final shared-master GitHub artifact was created. Do not call source-review artifact 16182871480 a final master artifact.

## Editorial safeguards

Webber's two incidents were qualifying and Saturday warm-up, before the race. The two Webber photos both depict the SECOND incident and are labelled accordingly. The first 45s of the video titled “Aftermath...” actually contains racing coverage, not the later aftermath: it is used only as general period context. Practice pit-lane photo is labelled as practice. Garage broadcast images follow Dumbreck's crash, not fabricated withdrawal footage. The aero annotation is qualitative, not CFD or an official investigation reconstruction. Conclusion concerns the 1999 campaign, not an assertion that Mercedes never returned to Le Mans.

The original Remotion main-branch update inadvertently triggered pre-existing broad workflow render.yml. That run 48091762796 and obsolete import 48091762620 were CANCELLED and verified cancelled. Further CLR imports ran on isolated branch `yub-clr-1999-private-edit`; no unrelated project was intentionally rendered. Two dedicated private-review workflow files remain in the repository and trigger only if their own paths are pushed. No always-on monitor or scheduled task was created. Owner was asked to stop the S25 loop after the two successful CLR jobs; remote phone stop is not independently verified.
