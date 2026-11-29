import base64
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError
import wave

from tools import gemini_tts as tts, yub_narration


def example_wav():
    data = io.BytesIO()
    with wave.open(data, "wb") as wav:
        wav.setparams((1, 2, 24000, 0, "NONE", ""))
        wav.writeframes(b"\x10\x00" * 3000)
    return data.getvalue()


class GeminiTests(unittest.TestCase):
    def setUp(self):
        self.body = tts.request_body([tts.Turn("First.\n\nSecond.")],
                                     model=tts.MODELS[0], voice=tts.VOICE, style=tts.STYLE)

    def test_one_request_and_cache_reuse(self):
        wav = example_wav()
        response = {"status": "completed", "steps": [
            {"type": "model_output", "content": [
                {"type": "audio", "data": base64.b64encode(wav).decode()}
            ]}
        ]}
        opener = MagicMock()
        opener.open.return_value.__enter__.return_value = io.BytesIO(json.dumps(response).encode())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
                    patch.object(tts, "build_opener", return_value=opener):
                tts.generate(self.body, root / "one.wav", root / "cache")
                tts.generate(self.body, root / "two.wav", root / "cache")
            self.assertEqual((root / "one.wav").read_bytes(), wav)
            self.assertEqual((root / "two.wav").read_bytes(), wav)
        opener.open.assert_called_once()
        request = opener.open.call_args.args[0]
        self.assertEqual(request.get_header("X-goog-api-key"), "test-key")
        self.assertNotIn("test-key", request.full_url)
        self.assertEqual(json.loads(request.data)["input"][0]["content"][0]["text"], "First.\n\nSecond.")

    def test_quota_failure_redacts_and_does_not_cache_or_retry(self):
        quota = {"error": {"status": "RESOURCE_EXHAUSTED", "message": "limit for test-key",
                           "details": [{"@type": "type.googleapis.com/google.rpc.QuotaFailure",
                                        "violations": [{"quotaMetric": "generate", "quotaValue": "3"}]}]}}
        error = HTTPError(tts.URL, 429, "Quota", {}, io.BytesIO(json.dumps(quota).encode()))
        opener = MagicMock()
        opener.open.side_effect = error
        with tempfile.TemporaryDirectory() as directory, \
                patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
                patch.object(tts, "build_opener", return_value=opener):
            root = Path(directory)
            with self.assertRaisesRegex(tts.TTSError, "HTTP 429.*RESOURCE_EXHAUSTED.*quotaValue") as result:
                tts.generate(self.body, root / "out.wav", root / "cache")
            self.assertNotIn("test-key", str(result.exception))
            self.assertFalse(list(root.rglob("*.wav")))
        opener.open.assert_called_once()

    def test_missing_key_never_opens_connection(self):
        with patch.dict("os.environ", {}, clear=True), patch.object(tts, "build_opener") as opener:
            with self.assertRaisesRegex(tts.TTSError, "No Gemini request"):
                tts.synthesize(self.body)
        opener.assert_not_called()

    def test_dialogue_roles_and_free_tier_models(self):
        body = tts.request_body([tts.Turn("One", "Buyer"), tts.Turn("Two", "Seller")],
                                model=tts.MODELS[1], voice="Fenrir", style="Fast",
                                speakers={"Buyer": "Fenrir", "Seller": "Orus"})
        self.assertEqual(body["input"][0]["content"][1]["annotations"][0]["speaker"], "Seller")
        self.assertEqual(body["generation_config"]["speech_config"]["speakers"][1]["voice"], "Orus")
        with self.assertRaisesRegex(tts.TTSError, "free-tier"):
            tts.request_body([tts.Turn("One")], model="gemini-paid", voice="Kore", style="Fast")

    def test_picture_cues_and_cache_key(self):
        spec = yub_narration.read_manifest(Path("videos/jaguar-xj220/narration.json"))
        self.assertLessEqual(spec["lines"][-1]["end"], 36)
        a = yub_narration.body_for(spec, tts.MODELS[0], "Fenrir")
        b = yub_narration.body_for(spec, tts.MODELS[0], "Kore")
        self.assertNotEqual(tts.cache_key(a), tts.cache_key(b))
        self.assertEqual(len(a["input"][0]["content"]), 1)
        self.assertIn("Half the cylinders", a["input"][0]["content"][0]["text"])

    def test_places_aligned_cues_into_fixed_audio_duration(self):
        spec = {"lines": [{"start": .2, "end": .8, "text": "One"},
                          {"start": 1.0, "end": 1.8, "text": "Two"}]}
        raw = b"\x10\x00" * 24000
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(yub_narration, "align_lines", return_value=[(.1, .2), (.5, .6)]), \
                patch.object(yub_narration, "decoded", return_value=raw):
            out = Path(directory) / "aligned.wav"
            yub_narration.placed_recording(Path("raw.wav"), spec, 2.0, out)
            with wave.open(str(out), "rb") as audio:
                self.assertEqual(audio.getnframes(), 48000)
                audio.setpos(4799)
                self.assertEqual(audio.readframes(1), b"\0\0")
                audio.setpos(5000)
                self.assertEqual(audio.readframes(1), b"\x10\x00")
                audio.setpos(20000)
                self.assertEqual(audio.readframes(1), b"\0\0")


if __name__ == "__main__":
    unittest.main()
