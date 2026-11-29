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

Omit `picture_artifact` to produce a recording for an existing local render. The action runs offline contract tests first and saves successful audio to the Actions cache. The recording and optional master are downloadable build artifacts. Enable the workflow only on trusted branches because the generation step uses the repository secret.

For a publishing-ready master, include an episode `publishing.json` alongside `narration.json`. The finished master artifact contains the MP4 and its production manifest. Its ID and video hash are returned as `master_artifact_id` and `master_sha256` to the calling workflow. See [YUB publishing](../publishing/zernio/README.md) for approval and scheduling.
