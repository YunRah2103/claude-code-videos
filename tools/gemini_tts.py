"""Generate a complete YUB recording with Google's Gemini Developer API."""
import base64
import binascii
from contextlib import closing
from dataclasses import dataclass
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
import wave

URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
MODELS = ("gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts")
VOICE = "Fenrir"
STYLE = (
    "Energetic British automotive narrator, punchy and conversational with clear diction, "
    "light dry humour and short pauses. Begin right away and land the last line with dry disbelief. "
    "Keep the pace moving without rushing. Voice only."
)
CACHE = Path("out/.gemini-tts")


class TTSError(RuntimeError):
    """A generation or credential failure. Requests are never retried."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


@dataclass(frozen=True)
class Turn:
    text: str
    speaker: str | None = None


def request_body(turns, *, model, voice, style, speakers=None):
    if model not in MODELS:
        raise TTSError(f"Choose a documented free-tier TTS model: {', '.join(MODELS)}.")
    turns = tuple(turns)
    if not turns or any(not turn.text.strip() for turn in turns):
        raise TTSError("The narration must contain spoken text.")
    content = []
    for turn in turns:
        annotation = {"type": "speech_metadata", "style": style}
        if turn.speaker:
            if not speakers or turn.speaker not in speakers:
                raise TTSError("Each dialogue turn needs a configured speaker.")
            annotation["speaker"] = turn.speaker
        content.append({"type": "text", "text": turn.text, "annotations": [annotation]})
    config = (
        {"speakers": [{"speaker": name, "voice": chosen} for name, chosen in speakers.items()]}
        if speakers else [{"voice": voice}]
    )
    return {
        "model": model, "store": False,
        "input": [{"type": "user_input", "content": content}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": config},
    }


def cache_key(body):
    payload = json.dumps(body, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(payload).hexdigest()


def validated_wav(data):
    try:
        with wave.open(io.BytesIO(data)) as wav:
            frames = wav.getnframes()
            return (
                wav.getparams()[:3] == (1, 2, 24000)
                and frames >= 2400
                and len(wav.readframes(frames)) == frames * 2
            )
    except (EOFError, ValueError, wave.Error):
        return False


def error_message(error, key):
    if error.code != 429:
        return f"Gemini TTS stopped on HTTP {error.code}."
    try:
        payload = json.loads(error.read(65536)).get("error", {})
        details = payload.get("details", [])
        quota = [d for d in details if d.get("@type", "").endswith(("QuotaFailure", "RetryInfo"))]
        message = " ".join(str(payload.get(name, "")) for name in ("status", "message")).strip()
        if quota:
            message += " " + json.dumps(quota, ensure_ascii=False)
    except (AttributeError, TypeError, ValueError, OSError):
        message = ""
    message = " ".join(message.replace(key, "[REDACTED]").split())
    message = re.sub(r"AIza[\w-]{20,}", "[REDACTED]", message)
    return f"Gemini TTS stopped on HTTP 429: {message[:3500] or 'Google returned no quota details.'}"


def synthesize(body):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise TTSError("GEMINI_API_KEY is unavailable. No Gemini request was sent.")
    request = Request(
        URL, data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=240) as response:
            result = json.load(response)
    except HTTPError as error:
        with closing(error):
            raise TTSError(error_message(error, key)) from None
    except (URLError, TimeoutError, OSError):
        raise TTSError("Gemini TTS connection failed. No automatic retry was made.") from None
    except ValueError:
        raise TTSError("Gemini returned invalid JSON.") from None

    try:
        output = [
            part for step in result["steps"] if step.get("type") == "model_output"
            for part in step.get("content", []) if part.get("type") == "audio"
        ]
        if result.get("status", "completed") != "completed" or len(output) != 1:
            raise ValueError
        data = base64.b64decode(output[0]["data"], validate=True)
    except (AttributeError, KeyError, TypeError, ValueError, binascii.Error):
        raise TTSError("Gemini did not return one complete audio recording.") from None
    if not validated_wav(data):
        raise TTSError("Gemini did not return a complete 24 kHz mono PCM WAV.")
    return data


def write_recording(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        try:
            file.write(data)
            file.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def generate(body, output, cache=CACHE):
    """Reuse an exact recording or make a single request while holding the cache lock."""
    cache.mkdir(parents=True, exist_ok=True)
    wav = cache / (cache_key(body) + ".wav")
    with wav.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = wav.read_bytes() if wav.is_file() else b""
        hit = validated_wav(data)
        if not hit:
            data = synthesize(body)
            write_recording(wav, data)
        if output.resolve() != wav.resolve():
            write_recording(output, data)
    print("Gemini TTS cache hit." if hit else "Gemini TTS generated one recording.")
    return output


def recording(turns, output, *, style=STYLE, speakers=None):
    body = request_body(
        turns, model=os.environ.get("GEMINI_TTS_MODEL") or MODELS[0],
        voice=os.environ.get("GEMINI_TTS_VOICE") or VOICE, style=style, speakers=speakers,
    )
    return generate(body, Path(output))


def dialogue(lines, voices, direction, output):
    roles = dict(voices.values())
    return recording(
        [Turn(text, voices[role][0]) for role, text, _ in lines], output,
        style=direction.strip(), speakers=roles,
    )
