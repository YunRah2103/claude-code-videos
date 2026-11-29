"""Generate or finish YUB narration against an existing picture and music bed."""
from argparse import ArgumentParser
import array
import json
import math
import re
from pathlib import Path
import subprocess
import sys
import wave

from tools import gemini_tts

RATE = 24000


def read_manifest(path):
    spec = json.loads(path.read_text(encoding="utf-8"))
    previous = 0
    for line in spec["lines"]:
        start, end = line["start"], line["end"]
        if not (math.isfinite(start) and math.isfinite(end) and previous <= start < end):
            raise ValueError("Narration cues must be finite, positive in length and non-overlapping.")
        previous = end
    return spec


def body_for(spec, model, voice):
    script = "\n\n".join(line["text"] for line in spec["lines"])
    return gemini_tts.request_body(
        [gemini_tts.Turn(script)], model=model, voice=voice,
        style=spec.get("style", gemini_tts.STYLE),
    )


def decoded(path, rate):
    return subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(rate), "-f", "s16le", "-",
    ])


def align_lines(recording, lines):
    """Locate each spoken line using the same forced alignment as the older renders."""
    from pocketsphinx import Decoder

    groups = [
        re.findall(r"[a-z]+(?:'[a-z]+)*", line.lower().replace("’", "'"))
        for line in lines
    ]
    if any(not group for group in groups):
        raise ValueError("Every cue needs a spoken line.")
    words = [word for group in groups for word in group]
    audio = decoded(recording, 16000)
    decoder = Decoder(samprate=16000, bestpath=False)
    missing = sorted({word for word in words if not decoder.lookup_word(word)})
    if missing:
        raise ValueError(f"Spell out or add phonetic alignment text for: {', '.join(missing)}")
    decoder.set_align_text(" ".join(words))
    decoder.start_utt()
    decoder.process_raw(audio, full_utt=True)
    decoder.end_utt()
    segments = [
        segment for segment in decoder.seg() or ()
        if segment.word not in ("<s>", "</s>", "<sil>", "[NOISE]")
    ]
    if [re.sub(r"\(\d+\)$", "", seg.word) for seg in segments] != words:
        raise ValueError("Forced alignment could not find the complete script in the cached recording.")
    positions = []
    i = 0
    for group in groups:
        positions.append((segments[i].start_frame / 100,
                          (segments[i + len(group) - 1].end_frame + 1) / 100))
        i += len(group)
    starts, ends = zip(*positions)
    clips = []
    for i, (start, end) in enumerate(positions):
        left = max(0.0, start - .065, (ends[i-1] + start) / 2 if i else 0.)
        right = min(end + .11, (end + starts[i+1]) / 2 if i+1 < len(starts) else len(audio)/32000)
        clips.append((left, right))
    return clips


def fit_clip(audio, seconds):
    speed = len(audio) / (RATE * 2 * seconds)
    if speed <= 1:
        return audio
    filters = []
    while speed > 2:
        filters.append("atempo=2")
        speed /= 2
    filters.append(f"atempo={speed:.7f}")
    return subprocess.check_output([
        "ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-",
        "-af", ",".join(filters), "-f", "s16le", "-",
    ], input=audio)


def write_pcm(path, audio):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", ""))
        out.writeframes(audio)


def placed_recording(path, spec, duration, output):
    if spec["lines"][-1]["end"] > duration:
        raise ValueError("A narration cue ends after the picture.")
    spans = align_lines(path, [line.get("alignment", line["text"]) for line in spec["lines"]])
    source = decoded(path, RATE)
    audio = bytearray(round(duration * RATE) * 2)
    for (start, end), line in zip(spans, spec["lines"]):
        at = round(line["start"] * RATE) * 2
        limit = round(line["end"] * RATE) * 2
        clip = source[round(start * RATE)*2:round(end * RATE)*2]
        duration_available = (limit - at) / (RATE * 2)
        clip = fit_clip(clip, max(duration_available - .065, .035))
        if not clip or len(clip) > limit-at:
            raise ValueError(f"Could not fit narration cue beginning at {line['start']:.2f}s.")
        samples = array.array("h", clip)
        if sys.byteorder != "little":
            samples.byteswap()
        edge = min(round(.005 * RATE), len(samples)//2)
        for i in range(edge):
            samples[i] = round(samples[i] * i / edge)
            samples[-1-i] = round(samples[-1-i] * i / edge)
        if sys.byteorder != "little":
            samples.byteswap()
        audio[at:at+len(clip)] = samples.tobytes()
        print(f"Narration cue {line['start']:.2f}–{(at+len(clip))/(2*RATE):.2f}s.")
    write_pcm(output, audio)


def picture_duration(path):
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True)
    return float(raw.strip())


def main():
    import os

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("key", "generate", "finish"))
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--model", default=os.environ.get("GEMINI_TTS_MODEL") or gemini_tts.MODELS[0])
    parser.add_argument("--voice", default=os.environ.get("GEMINI_TTS_VOICE") or gemini_tts.VOICE)
    parser.add_argument("--cache", type=Path, default=gemini_tts.CACHE)
    parser.add_argument("--recording", type=Path, help="Use a previously generated Gemini WAV.")
    parser.add_argument("--picture", type=Path)
    parser.add_argument("--music", type=Path)
    parser.add_argument("--mixer", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    try:
        spec = read_manifest(args.manifest)
        body = body_for(spec, args.model, args.voice)
        if args.mode == "key":
            print(gemini_tts.cache_key(body))
            return
        if args.output is None:
            parser.error("--output is required.")
        if args.mode == "generate":
            gemini_tts.generate(body, args.output, args.cache)
            return

        if any(path is None or not path.is_file() for path in (args.picture, args.music, args.mixer)):
            parser.error("Finish requires existing --picture, --music and --mixer files.")
        if args.output.resolve() in {path.resolve() for path in (args.picture, args.music)}:
            parser.error("Choose a separate output file.")
        duration = picture_duration(args.picture)
        if not math.isfinite(duration) or spec["lines"][-1]["end"] > duration:
            raise ValueError("The narration timeline exceeds the rendered picture.")
        # Check alignment dependencies before consuming generation quota.
        import pocketsphinx  # noqa: F401
        args.output.parent.mkdir(parents=True, exist_ok=True)
        raw = args.recording
        if raw is None:
            raw = args.output.with_suffix(".gemini-raw.wav")
            gemini_tts.generate(body, raw, args.cache)
        aligned = args.output.with_suffix(".gemini-aligned.wav")
        placed_recording(raw, spec, duration, aligned)
        subprocess.run([
            sys.executable, str(args.mixer), str(args.picture), str(args.music),
            str(args.output), "--voice", str(aligned),
        ], check=True)
        publishing_brief = args.manifest.with_name("publishing.json")
        if publishing_brief.is_file():
            from publishing.zernio import manifest as production_manifest

            production_manifest.write(publishing_brief, args.output, args.output.with_suffix(".production.json"))
    except (gemini_tts.TTSError, OSError, ValueError, KeyError, ImportError,
            subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from None


if __name__ == "__main__":
    main()
