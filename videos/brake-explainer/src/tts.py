"""Generate one complete recording and split it for the existing per-line renderer."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools import gemini_tts, yub_narration


def main():
    output = Path(sys.argv[1])
    lines = json.loads(Path(__file__).with_name("script.json").read_text())
    requested = {int(arg) for arg in sys.argv[2:]}
    needed = [
        (i, output / f"line_{i:02d}.wav") for i in range(len(lines))
        if (i in requested if requested else not (output / f"line_{i:02d}.wav").is_file())
    ]
    if not needed:
        return
    raw = gemini_tts.recording([gemini_tts.Turn("\n\n".join(lines))], output / "narration.wav")
    spans = yub_narration.align_lines(raw, [line.replace("ABS", "A B S") for line in lines])
    audio = yub_narration.decoded(raw, yub_narration.RATE)
    for i, path in needed:
        start, end = spans[i]
        yub_narration.write_pcm(path, audio[round(start*24000)*2:round(end*24000)*2])


if __name__ == "__main__":
    try:
        main()
    except (gemini_tts.TTSError, ValueError) as error:
        raise SystemExit(str(error)) from None
