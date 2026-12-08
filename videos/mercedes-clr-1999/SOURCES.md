# Actual sources used in YUB 008 CLR

Private creative prototype only. Public availability and technical acquisition are not reuse permission. No public publication was approved. No stock or generated vehicle imagery is present.

## Moving archive and archival audio

1. Duke Video: “24 Hours of Le Mans 1999 | Peter Dumbreck's Shocking Mercedes flip!”
   - https://www.youtube.com/watch?v=e21ZjwZGjiQ
   - Actual downloaded excerpt: 0:00–1:00; H.264/AAC 656×480, 25fps, 60.000s, 5,547,040 bytes.
   - SHA256 `f497e9e7868afdd95510985db61fa8fc6a25cd5a1e79097f4efff3f7127511d3`.
   - S25 completed job https://github.com/YunRah2103/Remotion-gpt-chat/issues/309 . Owner-only draft Release, not a public media link.
   - #307 requested 90s from a source listed as 89s and failed duration/dimension/codec validation. #309's shorter 60s excerpt passed; do not retry #307.
   - Actual selected passage times are in edit-plan.json. Opening: 0:28.00–0:30.60, the broadcast's own slower replay. Payoff: 0:27.25–0:29.00 then 0:08.40–0:10.60. Garage material approximately 0:43.8–0:50.65.
   - Rights unverified; Duke Video/source broadcast rights need verification before public publication. Retain existing source identification; no claim of a new footage licence.

2. lemanslegend: “1999 - Le Mans - Aftermath of Mark Webber's warm-up accident”
   - https://www.youtube.com/watch?v=5TSzQoCGmDY
   - Actual downloaded excerpt: 0:00–0:45; H.264/AAC 480×360, 25fps, 45.000s, 3,907,900 bytes.
   - SHA256 `5895ba316ddaef13f06fab8a790f28b30377cf0512ae3ef3c5b38ac417731f4c`.
   - S25 completed job https://github.com/YunRah2103/Remotion-gpt-chat/issues/308 . Owner-only draft Release.
   - IMPORTANT: the first 45s contains general racing coverage, not the later Webber aftermath. The edit uses approximately 0:08.9–0:12.55 as general period racing context. It does not claim this moving excerpt shows Webber's crash.
   - Eurosport broadcast identification is preserved. Rights unverified.

Authenticated import: https://github.com/YunRah2103/Remotion-gpt-chat/actions/runs/48092225071 ; source-review artifact 16182871480, one-day retention. Use completed jobs and the existing yunex-v4-import action for recovery after artifact expiry. No public Release was created to expose the source footage.

## Period photographs

- Webber Saturday warm-up photo sequence, Frederic Le Floc'h, reproduced from the 1999 ACO Le Mans Annual, via https://www.mulsannescorner.com/benzCLR1.html . Actual images https://www.mulsannescorner.com/CLRflip2.jpg and https://www.mulsannescorner.com/CLRflip5.jpg . These are two photographs of Webber's SECOND incident, not photographic proof of two different crashes. On-screen labels say Saturday warm-up / second incident. Copyright remains with the credited photographer; public reuse unverified.
- Pit lane during PRACTICE, Martin Lee / Karting Nord, Flickr scan transferred to Commons. File https://commons.wikimedia.org/wiki/File:Mercedes-Benz_CLR_-_Christophe_Bouchut,_Nick_Heidfeld_%26_Peter_Dumbreck_leaving_the_pits_during_practice_at_the_1999_Le_Mans_(51971567620).jpg . CC BY-SA 2.0 https://creativecommons.org/licenses/by-sa/2.0/ . Reframed and gently zoomed; credit in the film. This image is explicitly labelled as a practice photograph, not the race start or withdrawal. The listed 2022 file date refers to scanning/uploading, not a claim that the racing happened in 2022.
- Dumbreck aero freeze is an extracted frame from Duke footage at 0:07.96. The added upward arrow is qualitative illustration, not CFD, a force measurement, or an official accident reconstruction.

Other downloaded reference photographs were reviewed but do not appear in the final cut.

## Narrative verification

- ACO official press information, 2018, page 5 (1999 section): https://assets.lemans.org/explorer/pdf/courses/2018/24-heures-du-mans/press-kit/uk/le-mythe-en.pdf . Confirms Thursday qualifying and Saturday warm-up flights, survival, race flight and withdrawal.
- FIA AUTO issue 5, printed pages 30–32: https://www.fia.com/sites/default/files/auto5.pdf . Confirms Webber, Dumbreck and survival. Its loose “a day later” wording is not used for chronology.
- First-person Mercedes reserve Darren Turner interview: https://www.motorsportmagazine.com/articles/sports-cars/inside-mercedes-1999-le-mans/ . Confirms additional dive planes, starting the race, and withdrawal after Dumbreck's crash.
- Contemporaneous Norbert Haug statements: https://www.autosport.com/wec/news/mercedes-denies-flaw-in-race-car-5045167/5045167/ . Confirms decision to continue after Webber's two accidents; avoids suggesting no modifications were attempted.
- Aerodynamicist Michael J. Fuller's own technical analysis: https://www.mulsannescorner.com/techarticle3.html . Used for the qualitative pitch/downforce/underfloor-lift explanation. This is his engineering analysis, not an official investigation finding. No numerical pitch angle, speed or coefficient is invented.

## Newly created sound

- Gemini / Orus takes: https://github.com/YunRah2103/claude-code-videos/actions/runs/48089876849 , artifact 16180871605, retained to 22 December 2026. Each is the same complete 60-token script, with three different performance directions. Take 02-eyewitness is used at original speed.
- Objective take durations: 28.320 / 28.340 / 27.990 seconds. All 60 tokens were aligned for timing. No subjective listening comparison was possible in this session. Do not claim the selected take passed a human-ear naturalness or pronunciation review.
- Score is original, deterministic YUB composition generated by music.py. No subscription, third-party cue or purchased track.
- Archival audio follows the matching moving shots, with level reduction and narration-driven ducking. No synthesized engine is described as authentic.
