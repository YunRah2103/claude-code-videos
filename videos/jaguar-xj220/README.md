# YUB 003 · Jaguar XJ220

A 36-second vertical animated short. Finish the picture cut using the shared Gemini narration and mixing workflow below.

## Narration

> Imagine falling in love with a Jaguar supercar because it has a massive V12.
>
> Then Jaguar changes it to a V6.
>
> In 1988, Jaguar revealed the XJ220 concept with twelve cylinders and four-wheel drive.
>
> But the production car arrived with six cylinders and rear-wheel drive.
>
> Customers had put down deposits of fifty thousand pounds, and some wanted out.
>
> A legal battle followed, and Jaguar won.
>
> But here's the ridiculous part.
>
> The V6 Jaguar became the fastest production car in the world.
>
> Half the cylinders. Somehow, still the fastest.

| Time | Picture |
|---|---|
| 00:00–00:03 | The V12 leaves, the V6 lands, and the presenter recoils |
| 00:03–00:09 | The 1988 Birmingham Motor Show reveal |
| 00:09–00:16 | Exploded engine banks and the switch from four-wheel drive to rear-wheel drive |
| 00:16–00:23 | £50,000 deposit, the 1990 brochure, and the fictional court gag |
| 00:23–00:32 | Launch, chase, and the 213 mph reveal |
| 00:32–00:36 | Presenter reaction and closing line |

The [1988 concept](https://www.jaguarheritage.com/vehicle-collection/1988-jaguar-xj220-concept-car/) had a V12 and four-wheel drive. The [production XJ220](https://www.jaguarheritage.com/vehicle-collection/1992-jaguar-xj220-production-car/) had rear-wheel drive and reached about 213 mph in independent testing. [The Road Rat in the Jaguar archive](https://www.jaguarheritage.com/road-rat-spring-2021-xjr15-vs-xj220/) documents the V6 in the 1990 production brochure, £50,000 deposit payments, and the depositors' unsuccessful case. [Contemporary coverage](https://www.the-independent.com/news/uk/jaguar-in-court-battle-over-sales-of-supercar-1455273.html) describes the High Court dispute as it unfolded. The presenter, props, motor show action, and hearing are visual dramatisations.

## Render

The 3D renderer and cast come from Phantom Syntopia, with lighting, props, stage geometry and mesh utilities from the Ford GT production. Use Python with NumPy, Pillow, SciPy and ModernGL, an EGL driver, the DejaVu fonts, and FFmpeg.

```sh
mkdir -p out/jaguar-xj220
python videos/jaguar-xj220/src/render.py stills out/jaguar-xj220/stills --width 414
python videos/jaguar-xj220/src/render.py video out/jaguar-xj220/hook-preview.mp4 --width 414 --end 3
python videos/jaguar-xj220/src/render.py video out/jaguar-xj220/picture.mp4
```

The score is the original YUB Ford GT jazz-rock instrumental rendered with the TimGM6mb soundfont by Tim Brechbill. To regenerate it, copy `videos/ford-gt/src/score.py` to the output directory and run the copy. It writes `score.wav` beside the script and uses FluidSynth and the TimGM6mb General MIDI soundfont. Alternatively, give the mixer a supplied music file that covers 36 seconds.

```sh
python -m tools.yub_narration finish videos/jaguar-xj220/narration.json \
  --picture out/jaguar-xj220/picture.mp4 --music out/jaguar-xj220/score.wav \
  --mixer videos/jaguar-xj220/src/mix.py --output out/jaguar-xj220/Yub-003-Jaguar-XJ220.mp4
```

The finishing command generates or reuses the full Gemini recording, aligns its lines to the animation, and calls the mixer. With a Gemini recording from Actions, pass `--recording /path/to/narration.wav`. The mixer ducks the music under the narration and copies the picture stream. Keep all recordings, preview frames, and renders in the output directory.
