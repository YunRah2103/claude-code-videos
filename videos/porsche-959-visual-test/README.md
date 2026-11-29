# Porsche 959 · Blender visual test

The warehouse, officer, glass, paint, and lighting were built for this five-second test. The original episode still uses its established renderer. This stage has no TTS or publication step.

| Frames | Picture |
|---|---|
| 1–67 | Low front-quarter track past the silver car. The customs officer walks through the background. |
| 68–106 | Macro insert of an import record. The walnut stamp makes contact on frame 85. |
| 107–150 | Slow push toward the Porsche behind a striped barrier. |

Open Sans Bold is used for physical signage and document headlines. Open Sans Regular is reserved for supporting text. Pale cream type, charcoal surfaces, silver paint, and practical amber and blue fixtures make up the test palette. Future overlays should use the same type system and keep text out of the vehicle silhouette.

## Render locally

Install the official Blender 4.3.2 build, FFmpeg, the Open Sans font package, and the pinned Python packages in the repository requirements plus SciPy. Some Linux distribution builds disable Open Image Denoise. Use the official build for the settings below.

```sh
src=videos/porsche-959-visual-test
out=out/porsche-959-visual-test
mkdir -p "$out"
bash "$src/fetch-assets.sh" "$out/assets"
python "$src/paper.py" "$out/assets"
blender -b -t 8 --python-exit-code 42 -P "$src/film.py" -- \
  --assets "$out/assets" --out "$out/review" --scale 33 --samples 8 --frames 1 51 67 85 105 109 150
blender -b -t 8 --python-exit-code 42 -P "$src/film.py" -- \
  --assets "$out/assets" --out "$out/frames" --samples 8
python "$src/sound.py" "$out/score.wav"
ffmpeg -framerate 30 -i "$out/frames/%04d.png" -i "$out/score.wav" \
  -t 5 -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k \
  -movflags +faststart "$out/Yub-Porsche-959-Visual-Test.mp4"
```

The optional Actions workflow splits the native Cycles render across standard CPU runners. The operator can verify and download the encrypted intermediate archives without exposing unapproved renders. The certificate at `render-request.pem` is public. The operator keeps the associated private key outside Git. Generate a new RSA recipient certificate for each review render. Commit the public certificate on the production branch to trigger the workflow. It uses a one-day artifact lifetime.

## Asset provenance

- [1987 Porsche 959 by Luis Lara, Wire Wheels Club](https://wirewheelsclub.com/models/1987-porsche-959/) under the [Wire Wheels Club licence](https://wirewheelsclub.com/license/). The download permits use in private and commercial projects and restricts redistribution of source assets, including modifications. The FBX is fetched locally from the author's official mirror. Model changes are authored in the script and only rendered footage and stills are delivered. Body panels, glass, cabin, wheels, brake components, and front and rear lamp geometry come from the model. Paint, glass, trim, and other shaders are original for this test.
- [Concrete Floor Worn 001, Poly Haven](https://polyhaven.com/a/concrete_floor_worn_001), [CC0](https://polyhaven.com/license). The local downloader pins the diffuse, normal, and roughness maps by SHA-256.
- Open Sans is supplied by the OS font package. The installed release is distributed under Apache 2.0.
- Warehouse components, the officer silhouette, document, stamp, musical bed and foley are original work for this scene.
