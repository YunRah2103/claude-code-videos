# YUB 008 — Mercedes CLR: The Car That Flew

Status on 8 December 2026: PREPRODUCTION / FOOTAGE BLOCKED. No finished MP4. Nothing published or scheduled. Owner has been asked to start the already-installed S25 worker with `~/yunex-v4 --loop`; owner replied that they will start it now. Do not claim any queued job is acquired footage.

## Owner requirements

One premium archival mini-documentary, 1080×1920 H.264 MP4, 60fps output preserving original source cadence, approximately 25–30s. Real footage for the majority, Orus narration, subtle tension score, authentic racing audio, accurate synchronized captions. No Blender, vehicle assets, paid services, new downloader, social publication or scheduling. Test three openings internally; deliver one complete film only. Full audiovisual review remains required.

## Completed work

- Existing YUB Gemini TTS reused, with three different performance directions in `narration-takes.json`.
- Successful Actions run: https://github.com/YunRah2103/claude-code-videos/actions/runs/48089876849
- Voice artifact ID 16180871605, name `yub-clr-1999-three-orus-takes`, expires 22 December 2026.
- Actual downloaded 24kHz mono PCM WAVs: 01-restrained 28.320s, 02-eyewitness 28.340s, 03-investigative 27.990s.
- Preliminary forced alignment (PocketSphinx 5.0.4) recovered all 60 script tokens for each recording; this is timing assistance, NOT independent speech verification or a listening review.
- No take has been subjectively auditioned or selected. Runtime has no listening tool; do not invent auditory judgments. Owner listening or an audio-capable review is still needed to satisfy that requirement.
- Still photographs acquired: Martin Lee's two 1999 practice garage/pit-lane scans (CC BY-SA 2.0); car detail and Webber warm-up sequence reference from Mulsanne's Corner (rights unverified).
- Cloud yt-dlp: YouTube explicitly required bot/sign-in confirmation. Dailymotion m3u8 returned 403. Cloud browser showed title, Duke Video publisher, and 1:29 duration, but actual video never loaded. Do not repeat these cloud acquisition attempts or build another downloader.

## Existing phone worker — use directly

Read `YunRah2103/Remotion-gpt-chat` main `AGENTS.md`, `.github/skills/yunex-v4-footage/SKILL.md`, and `docs/YUNEX_S25_V4_AGENT_GUIDE.md`. Canonical helper is on `experiments/s25-footage-worker-v4-10min-20261012`. No worker modification or reinstall is assigned.

Two OWNER-AUTHORED OPEN jobs were created using exact helper-generated bodies:

| Job | Source | Requested excerpt | Purpose |
|---|---|---|---|
| https://github.com/YunRah2103/Remotion-gpt-chat/issues/307 | https://www.youtube.com/watch?v=e21ZjwZGjiQ | 0–90s, 720p landscape; actual source is 89s | Duke Video's 1999 Dumbreck race crash and broadcast reactions |
| https://github.com/YunRah2103/Remotion-gpt-chat/issues/308 | https://www.youtube.com/watch?v=5TSzQoCGmDY | 0–45s, 720p landscape | Mark Webber warm-up aftermath; do not mislabel as footage of the take-off itself |

Both were pending at last check. Phone loop must actually run. Do not remotely restart, upgrade or reinstall it. Unknown-rights downloads go to owner-only DRAFT Releases. Look for a real `YUNEX_PHONE_DONE_V4` owner comment and verify actual bytes/full decode. Import into an editing job in Remotion-gpt-chat with the EXISTING `.github/actions/yunex-v4-import` action and `permissions: contents: write`, `issues: read`. Do not make draft footage public for convenience. Connector supports authenticated Actions artifact downloads and returns a transient downloadable ZIP.

## Historical verification and script

Script in `narration-takes.json` is 60 spoken tokens (~28 seconds). It says BOTH drivers survived ALL THREE incidents, not three different drivers. It locates Webber's two flights BEFORE the race. Conclusion is the end of the 1999 campaign, not a false claim that Mercedes never returned to Le Mans.

| Claim | Evidence |
|---|---|
| Webber's CLR flew in qualifying and race-day warm-up; Dumbreck's flew in the race | ACO official 2018 press kit, page 5: https://assets.lemans.org/explorer/pdf/courses/2018/24-heures-du-mans/press-kit/uk/le-mythe-en.pdf |
| Mercedes started after the two Webber incidents, with front dive planes added | First-person Darren Turner account: https://www.motorsportmagazine.com/articles/sports-cars/inside-mercedes-1999-le-mans/ ; contemporaneous Haug statements: https://www.autosport.com/wec/news/mercedes-denies-flaw-in-race-car-5045167/5045167/ |
| Dumbreck crossed the barriers; both drivers survived all three crashes | ACO press kit; FIA AUTO issue 5, printed pp30–32: https://www.fia.com/sites/default/files/auto5.pdf |
| Nose-up pitch could reduce downforce and expose the underfloor to lift | Engineer Michael J. Fuller's own analysis: https://www.mulsannescorner.com/techarticle3.html . It is an engineering explanation, not the official accident investigation. Keep narration qualitative, conditional and free of invented thresholds. |
| Sole remaining CLR withdrawn after Dumbreck's crash | Turner's first-person account and ACO press kit |

The FIA article itself loosely describes Webber's second incident as a day later; use ACO's precise Thursday qualifying / Saturday warm-up chronology.

## Editorial treatment (provisional until moving sources are inspected)

- Opening alternatives to build and compare internally: (A) start at nose lift, (B) already airborne, (C) very short approach into take-off. Narration begins immediately in every version. Do not report an opening winner before reviewing real footage.
- Hook text: THIS MERCEDES / COULD FLY. Warm off-white with one restrained amber emphasis; no opening logo.
- Keep the full landscape frame for the flight, using a dark editorial matte rather than cropping out the airborne car. Crop only verified safe racing/detail shots. Do not oversharpen or interpolate archive motion.
- Story order: flight hook → 1999 → Webber twice before race → decision to start → Dumbreck flight → simple nose-up lift explanation → survival → withdrawal.
- Use genuine Webber warm-up aftermath and clearly dated photos for his section, never Dumbreck's flight disguised as Webber's.
- Archive garage photographs show PRACTICE, not the withdrawal. Do not falsely present them as exact footage of the team withdrawing.
- Caption groups of 3–6 words, safe inside approximately x90–900 and y1250–1510, checked against original speech. Final caption times await listening and selected take.
- No voice speed change. Final edit should run approximately 28.5–29.5s around the selected original WAV.
- Original subtle tension score or a cleared existing cue; actual engine/TV audio only from acquired CLR sources. Do not substitute synthesized engines as authentic. Music ducked well below voice, momentary silence before the major flight, no constant impacts or whooshes.

## Publication copy (draft)

TikTok: Three airborne incidents. Two drivers. One disastrous Le Mans campaign. The Mercedes CLR, 1999. #MercedesCLR #LeMans #MotorsportHistory #YUBCars

YouTube title: The Mercedes That Flew at Le Mans | CLR, 1999

YouTube description: At the 1999 24 Hours of Le Mans, Mark Webber's Mercedes CLR went airborne twice before the race. Peter Dumbreck then suffered another airborne crash during the race. Both drivers survived, and Mercedes withdrew its remaining car. An archival YUB Cars mini-documentary. Synthetic narration: Gemini / Orus. Full footage/photo credits must be finalized from the actual edit before release. #Shorts #MercedesCLR #LeMans

Suggested publication test: 17:00 Europe/London on a day selected AFTER the owner approves the finished film and reuse permissions are verified. This is a test slot consistent with owner preference, not an analytics-based claim.

## Next step

Read comments on #307 and #308. If completed, import real assets using existing action, scout exact source cut points, compare all three Orus takes by listening, build/test three openings, render one edit, review entire exported MP4 with audio, verify 1080×1920/60fps/H264/AAC/full decode/captions/mix and finish shared master packaging. Public publication requires appropriate reuse permission and separate explicit owner approval.
