# YUB 007 Revision B — render and delivery handoff

Updated 2 December 2026, 18:53 Europe/London. This file is the durable continuation entry point.

## Current state

All 77 picture jobs in the reviewed continuation run completed successfully. The master assembly job failed on a GitHub/Azure artifact download with HTTP 503, "Egress is over the account limit", while retrieving the original tachometer segment yub007-cut-339. No verified final Rev B MP4 or publishing artifact has been delivered yet.

Only failed jobs were requested for retry on 2 December at about 18:52. Inspect the run's current attempt before taking any further action. Do not start a fresh whole-film render.

- Repository: YunRah2103/claude-code-videos
- Branch: ccr-e1faef6c-0xpkp7. Do not modify main.
- Reviewed source/render commit: 3320b07ab55633c15104e44ae7ee109e02a2a81e
- Active reviewed workflow/run: https://github.com/YunRah2103/claude-code-videos/actions/runs/46881131064
- Workflow file: .github/workflows/yub007-revb-finish.yml
- Failed first-attempt master job: 143520717030
- New picture artifact prefix: yub007-revb-reviewed-cut-
- Successful picture outputs remain in that run; do not regenerate them to fix a download/assembly failure.

## Inputs and completed frame accounting

The final timeline is exactly 624 native frames at 30 FPS, 20.8 seconds, 1080 x 1920.

The prepare job selected 139 completed Revision B frames from run 46877100114, plus 51 unchanged original tachometer frames. The continuation rendered the other 434 frames. Segment coverage was checked before rendering: no missing or overlapping frames.

1. Reviewed continuation run 46881131064: 77 successful picture artifacts, named yub007-revb-reviewed-cut-FIRST.
2. Preceding run 46877100114: 19 completed cached artifacts named yub007-revb-cut-FIRST, accounting for 139 frames. The workflow prepare.outputs.reuse lists the exact starts to retain. Exclude older shift-shot outputs.
3. Original tachometer run 46749415803: artifacts yub007-cut-339 (ID 15546192470), yub007-cut-355 (15547224224), yub007-cut-371 (15547268696), yub007-cut-387 (15548098411). These contain 16, 16, 16 and 3 frames respectively, covering [339,390).
4. Existing continuous Orus voice: run 46738899397, artifact yub007-orus, ID 15536996844, member orus-raw.wav. SHA-256 f810eb22c0f73d34b6d22dd4dcda6b42fddbb89ad0ed42fb8e38fa71fc5fb456. Duration 20.08 s; first speech signal about 0.003 s.
5. Original completed film for before/after comparison: Library file libfile_0ff3a3b98a5081919071096e96f48a2c, named Yub-007-McLaren-F1(1).mp4. Materialize that exact input through the Library reader. Do not substitute the original film for Rev B delivery.

Artifacts have finite retention, generally seven days. Act before expiry and preserve the completed final deliverables durably.

## Continue safely

Read the current workflow and run/job status first. The only failed first-attempt job was master; all picture jobs succeeded. The retry request used:
mcp__codex_apps__github_rerun_failed_workflow_run_jobs({repo_full_name:"YunRah2103/claude-code-videos",run_id:46881131064}).

If the retry succeeds, obtain the verified master artifact and QA artifact. If it fails again, inspect the actual latest job log before retrying or changing code. A retry after the transient download error is intended to reuse completed picture artifacts, not render pictures again. Do not introduce paid services, alternate accounts to evade limits, or paid TTS.

The workflow master already knows how to download selected cached segments, add the original RPM segments, concatenate, mix, run numerical QA and invoke .github/actions/yub-master. Follow that logic exactly if assembly must be recovered elsewhere. Four-frame human/cabin segments and eight-frame exterior segments coexist: never assume every artifact spans eight frames. Derive durations from workflow matrix bounds or decode actual files.

The local scratch workspace was cleaned during inactivity; earlier local previews, private source caches and uncommitted handoff files are no longer reliable inputs. All final source code is committed. Clone the specified branch afresh if needed. An unauthenticated public git clone worked earlier; gh was not logged in locally. Prefer the connected GitHub tools for writes and artifact downloads.

Do not edit the running workflow merely to record status: its push trigger/concurrency can cancel a live run. This handoff file itself is safe to update.

## Source and visual changes

- videos/mclaren-f1-record/film_revb.py
- videos/mclaren-f1-record/edit_revb.py
- assets/environments/automotive-test-track/stage_revb.py
- videos/mclaren-f1-record/revision-b.md
- videos/mclaren-f1-record/publishing.json
- .github/workflows/yub007-revb-finish.yml

The original film.py, edit.py, XP5 vehicle/master library and integrations were preserved. The renderer reuses the same licensed detailed car and driving rig.

Three native 24-frame opening studies were rendered and compared: moving flyby, front tracking, rear pursuit. Flyby was selected for its front/side/rear progression within 0.8 s, then its first-frame framing was tightened. The selected first five seconds were rendered as 150 unique native frames and reviewed before the full production; a 1080-wide opening still was also reviewed for paint visibility and grain.

Other changes: varied instanced woodland, photographic asphalt/verge detail, aerial perspective, brighter XP5 lighting, period CRT/tools/workshop dressing, work clothes and rear-framed engineer heads, larger mobile-safe figures/captions, record graphic retained through the closing narration and final flyby. No unfinished YUB presenter is used.

A motion preview caught the inherited hand missing the visible lever. The final shift-only posture and reach were corrected and the complete 36-frame wheel-to-lever-to-wheel preview reviewed. For shift only: seated anchor Y=.03; wheel targets X=+/-.21,Y=-.49,Z=.79; right gear target (-.29836,-.48104,.58097). The visible knob is near (-.25,-.50,.52), located by ray cast through the cabin window. Contact aligns with the 8.45 s gear-change sound. Other shots keep their existing driver placement.

## Audio and QA already performed

The original mix measured approximately -13.04 LUFS, -1.31 dBTP. The Orus recording is reused, with high-pass and gentle compression, smooth engine ducking, brighter original synthesized V12 harmonics and less music ducking. Measured narration over bed in the PCM mix was about 15.44, 22.23, 9.93 and 8.64 dB across the spoken sections. Do not claim human listening if only measurements were performed.

135 repository unit tests passed, including again after the final gear correction. Blender/Python source compiled. Vehicle library and original film/mixer source were checked unchanged against baseline commit b2214c7cd1e85445b8b5ed68c6e9ced574eb8ab8.

Numerical file checks alone are not final visual QA. No final exported MP4 has yet been reviewed.

## Finish and deliver

Expected final filename: Yub-007-McLaren-F1-RevB.mp4.

The final master must go through the shared yub-master action and Zernio artifact-reader verification. It does not publish. Obtain the final artifact ID, exact video SHA-256 and production.json from the successful reviewed workflow attempt. QA artifact name is yub007-revb-reviewed-qa; it should include picture.mp4, titles.ass, mix.wav, qa.json and sampled review frames.

Download the actual master and run:
python3 videos/mclaren-f1-record/qa.py PATH/TO/Yub-007-McLaren-F1-RevB.mp4 PATH/TO/qa.json

Check the exact file for 1080x1920, H.264, 30/1 FPS, 624 decoded frames, 20.8 s, zero consecutive identical decoded frames, full decode and safe audio true peak. Inspect every revised shot, the complete exported picture, caption placement, brightness/flicker, gear contact and ending. Correct significant remaining issues before declaring completion.

Generate before/after stills from the original and actual final MP4. Useful times: .60 s opening, 3.9 s road, 5.6 s workshop, 6.8 s engineering, 8.4 s gear, 14.9 s speed and 18.4 s ending. Create a review sheet for every shot and retain the complete decoded-frame sequence/contact sheets for checking.

Deliver the final MP4, the updated publishing artifact ZIP (exact MP4 plus production.json), standalone production.json, verified SHA-256, artifact ID, render commit SHA, a concise improvement summary and before/after stills. Save finished deliverables durably using the available Library workflow before linking them. Keep public source-model redistribution restrictions: do not include private vehicle meshes, source archives or transfer keys in delivery packages.

Do not publish without owner approval. Do not declare completion based solely on successful rendering.
