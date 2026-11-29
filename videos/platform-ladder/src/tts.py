"""Generate the episode's entire two-speaker recording with the shared Gemini client."""
from pathlib import Path
import sys

from script import DIRECTION, LINES, VOICES

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.gemini_tts import TTSError, dialogue

if __name__ == "__main__":
    try:
        dialogue(LINES, VOICES, DIRECTION, sys.argv[1])
    except TTSError as error:
        raise SystemExit(str(error)) from None
