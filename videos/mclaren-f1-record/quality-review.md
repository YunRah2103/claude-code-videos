# YUB 007 production review

The final speech recording is 20.08 seconds. The picture timeline is 624 native frames at 30 FPS, or 20.8 seconds. The final 0.7 seconds give the engine a short finish after the spoken payoff.

## Opening comparison

Three low-cost 0.8-second camera studies were rendered frame by frame at 30 FPS.

| Study | Vehicle clarity | Movement and storytelling | Decision |
| --- | --- | --- | --- |
| Roadside pass | First composition made the car too small | The car crosses the observer's position and communicates speed immediately | Selected with a closer first frame, shorter shutter and a tachometer cut at 0.4 seconds |
| Front tracking | Readable body shape throughout | Strong road movement with a stable vehicle composition | Used later in the acceleration sequence |
| Rear pursuit | Clear rear shape | Conveys sustained speed and supports the record reveal | Used during the build and record reveal |

## Storyboard corrections

The complete 15-shot storyboard was checked against the final speech timing. Revisions included driver reach, left and right hand targets, finger grip, cabin lighting, the gear-change camera, instrument parenting, engineer orientation, hand targets at the engine and laptop, a walking approach and a closed workshop environment. The initial pass framing was tightened and its shutter shortened to preserve vehicle clarity.

Driving shots use wheel roll derived from travelled distance. Small body heave and pitch provide suspension response. Camera tracking and roadside geometry use the same scene trajectory. Milestone cuts compress elapsed time and show speeds corresponding to the displayed 200, 220 and 240 mph stages. This editorial time compression is disclosed in the description.

Word-level forced alignment identified a 0.12-second delay at 220 mph, a 0.21-second delay at 240 mph and a late 8,300 RPM graphic. The final mastering pass corrects these to the spoken word starts and refines caption boundaries. The final sound pass also matches the two visible tachometer curves and places the main shift clack at the gear-lever reach.

## Audio

The original synthesized V12 sound uses six firing events per engine revolution, RPM changes, throttle lifts, mechanical shifts, wind, tyre noise and flyby Doppler and distance changes. The accompanying pulse score is original synthesis. Orus is the narrator. No Andy Wallace voice or dialogue is recreated.

The initial unmastered mix measured approximately −14 LUFS integrated and −2.1 dBTP. The final export uses a −14 LUFS loudness target and a −1 dBTP limiter target. The exact exported file is checked separately using `qa.py`.

## Human pose correction

Native close-ups revealed an overextended arm silhouette. The final recovery pass disables IK stretching, brings workshop hand targets within natural reach and moves the driver close-up camera away from the foreground arm. It replaces the human shots while retaining the completed exterior and instrument footage.

## Final verification

The master workflow records dimensions, codec, decoded frame count, consecutive identical decoded frames, duration, full-file decode, loudness and true peak in `qa.json`. Playback and final subjective review remain pending until the full render completes. Audience performance targets require post-publication analytics.
