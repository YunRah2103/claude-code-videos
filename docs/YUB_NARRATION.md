# YUB narration

Set `GEMINI_API_KEY` in the local environment or in the repository's Actions secrets. Use an API key from a Google AI Studio project on the free tier. Google sets billing at the project level. The pipeline has no billing controls, uses Google's documented free-tier standard TTS models, and stops if a request fails. It defaults to `gemini-3.8-flash-tts` and `Fenrir`. Set `GEMINI_TTS_MODEL` to `gemini-3.8-flash-lite-tts` or `GEMINI_TTS_VOICE` to another supported voice as needed. See [Google's speech generation guide](https://ai.google.dev/gemini-api/docs/speech-generation) and [pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.8-flash-tts).

## Produce a short

1. Save the ordered transcript and target time ranges as `videos/<episode>/narration.json`. Use the [Jaguar manifest](../videos/jaguar-xj220/narration.json) as a template. Add `alignment` text for abbreviations and numbers where the spoken words differ from the script.
2. Render the picture and prepare a music track. The episode's `src/mix.py` should accept the picture, music, output and `--voice` options and mix its own sound effects. See the [Jaguar finish command](../videos/jaguar-xj220/README.md#render).
3. Run `python -m tools.yub_narration finish` with those inputs. FFmpeg, ffprobe and the dependencies in `requirements.txt` are required, along with any mixer-specific dependencies. The finisher generates one continuous recording, aligns its spoken lines to the cue ranges and calls the existing mixer. A retry after a local alignment failure can reuse the generated recording. `--recording` accepts the Gemini WAV from Actions.

Successful generations are cached by model, voice, style and transcript. Changing picture or cue timing reuses the audio. The cache and rendered media stay under `out/`. HTTP 429 stops immediately and prints Google's quota details with credentials redacted.

## Run in GitHub Actions

Call the reusable workflow from a trusted production workflow. To master the short on GitHub, first upload a same-run artifact with `picture.mp4` and `music.wav` at its root.

```yaml
permissions:
  contents: read
  actions: read

jobs:
  narration:
    needs: picture
    uses: ./.github/workflows/yub-gemini-tts.yml
    with:
      episode: jaguar-xj220
      picture_artifact: yub-picture
    secrets:
      GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
```

The caller must grant `contents: read` and `actions: read`. A production completes after the shared packaging action uploads the final mix and downloads its ZIP through the same reader Zernio uses. The job summary contains the artifact ID, download link and full publishing manifest. Downstream jobs receive `master_artifact_id`, `master_artifact_url` and `master_sha256`.

An already mixed master produced by another renderer must go through the same `./.github/actions/yub-master` action in its trusted workflow. Pass the episode slug and final MP4 path, with FFprobe available. The action checks for video and audio, packages the MP4 and `production.json`, uploads them and verifies the downloaded artifact. Return its artifact ID with the preview. See [YUB publishing](../publishing/zernio/README.md) for approval and scheduling.
