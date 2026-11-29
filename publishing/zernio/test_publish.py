import hashlib
import io
import json
import os
import tempfile
import unittest
import zipfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from publishing.zernio import drive, manifest, publish

POST_ID = "1" * 24
TARGETS = {"tiktok": "2" * 24, "youtube": "3" * 24}


class SchedulingTests(unittest.TestCase):
    def setUp(self):
        self.temp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.request_path = self.temp / "request.json"
        self.video = self.temp / "Yub-video-1.mp4"
        self.video.write_bytes(b"\x00\x00\x00\x14ftypisom")
        self.digest = hashlib.sha256(self.video.read_bytes()).hexdigest()
        self.when = (datetime.now(publish.LONDON) + timedelta(hours=2)).isoformat(timespec="seconds")
        metadata = manifest.metadata(json.loads(Path("videos/jaguar-xj220/publishing.json").read_text()))
        self.production = {"version": 1, "episode": "test-video", "publish": metadata,
                           "video": {"member": self.video.name, "bytes": 12, "sha256": self.digest}}
        self.request = {"production": self.production, "scheduled_for": self.when,
                        "approval": "publish-to-tiktok-and-youtube", "source": {"artifact_id": 129}}
        self.post = {"_id": POST_ID, "status": "scheduled", "scheduledFor": self.when, "platforms": [
            {"platform": platform, "status": "pending", "accountId": account}
            for platform, account in TARGETS.items()
        ]}
        self.enterContext(patch.dict(os.environ, {"APPROVED_COMMIT": "a" * 40}))
        self.enterContext(patch.object(publish, "report"))

    def run_schedule(self):
        self.request_path.write_text(json.dumps(self.request))
        publish.schedule(self.request_path)

    def artifact(self, member, data):
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as bundle:
            bundle.writestr("production.json", json.dumps(self.production))
            bundle.writestr(member, data)
        archive.seek(0)
        return archive

    def test_london_offsets_and_clock_changes(self):
        self.assertEqual(publish.london_time("2027-06-01T18:00:00+01:00").hour, 18)
        with self.assertRaises(publish.WorkflowError):
            publish.london_time("2027-03-28T01:30:00+00:00")
        first = publish.london_time("2027-10-31T01:30:00+01:00").astimezone(UTC)
        second = publish.london_time("2027-10-31T01:30:00+00:00").astimezone(UTC)
        self.assertEqual(second - first, timedelta(hours=1))

    def test_schedules_only_after_reservation_and_checks_remote_time_and_accounts(self):
        calls = []

        def fake_api(base, path, **kwargs):
            calls.append(path)
            if path == "/git/refs":
                self.assertEqual(kwargs["payload"]["ref"], f"refs/tags/zernio-reserved/{self.digest}")
                return {"ref": "created"}
            body = kwargs["payload"]
            self.assertEqual(body["externalId"], kwargs["idem"])
            self.assertEqual(body["timezone"], "Europe/London")
            self.assertNotIn("publishNow", body)
            self.assertEqual(body["mediaItems"], [{"type": "video", "url": "https://example.test/mp4"}])
            return {"post": {"_id": POST_ID}}

        def fake_upload(video):
            calls.append("upload")
            return "https://example.test/mp4"

        payload = {"platforms": [{"platform": platform, "accountId": account}
                                 for platform, account in TARGETS.items()]}
        with patch.object(publish, "api", side_effect=fake_api), \
             patch.object(publish, "upload", side_effect=fake_upload), \
             patch.object(publish, "video_file", return_value=self.video), \
             patch.object(publish, "prepare_post", return_value=payload), \
             patch.object(publish, "find_post", side_effect=[None, self.post]):
            self.run_schedule()
        self.assertEqual(calls, ["/git/refs", "upload", "/posts"])
        publish.report.assert_any_call(f"Zernio confirmed TikTok and YouTube are scheduled for {self.when} Europe/London.")

    def test_existing_post_skips_reservation_and_upload(self):
        with patch.object(publish, "find_post", return_value=self.post), \
             patch.object(publish, "api") as api, patch.object(publish, "upload") as upload:
            self.run_schedule()
            self.request["scheduled_for"] = "2000-01-01T18:00:00+00:00"
            with self.assertRaisesRegex(publish.WorkflowError, "existing post"):
                self.run_schedule()
        api.assert_not_called()
        upload.assert_not_called()

    def test_reservation_conflict_blocks_upload(self):
        with patch.object(publish, "find_post", return_value=None), \
             patch.object(publish, "video_file", return_value=self.video), \
             patch.object(publish, "prepare_post"), \
             patch.object(publish, "api", return_value=None), patch.object(publish, "upload") as upload:
            with self.assertRaisesRegex(publish.WorkflowError, "declined the upload reservation"):
                self.run_schedule()
        upload.assert_not_called()

    def test_missing_approval_modified_video_and_past_time_block_writes(self):
        with patch.object(publish, "find_post", return_value=None), \
             patch.object(publish, "video_file", return_value=self.video), \
             patch.object(publish, "api") as api:
            self.request["approval"] = "preview"
            with self.assertRaisesRegex(publish.WorkflowError, "explicit"):
                self.run_schedule()
            self.request["approval"] = "publish-to-tiktok-and-youtube"
            self.video.write_bytes(b"different file")
            with self.assertRaisesRegex(publish.WorkflowError, "does not match"):
                self.run_schedule()
            self.request["scheduled_for"] = "2000-01-01T18:00:00+00:00"
            with self.assertRaisesRegex(publish.WorkflowError, "more than two minutes"):
                self.run_schedule()
        api.assert_not_called()

    def test_partial_publication_fails_status_check(self):
        post = {"status": "partial", "platforms": [
            {"platform": "tiktok", "status": "failed", "errorCategory": "user_content"},
            {"platform": "youtube", "status": "published"},
        ]}
        with patch.object(publish, "find_post", return_value=post):
            with self.assertRaisesRegex(publish.WorkflowError, "publications failed"):
                publish.status(self.digest)
        publish.report.assert_any_call("youtube: published.")
        publish.report.assert_any_call("tiktok: failed. Zernio reports an error (user_content). See the Zernio dashboard for details.")

    def test_schedule_response_must_match_the_approved_time_on_each_platform(self):
        self.post["platforms"][0]["scheduledFor"] = "2000-01-01T18:00:00Z"
        with self.assertRaisesRegex(publish.WorkflowError, "different from the approved London time"):
            publish.verify_schedule(self.post, publish.london_time(self.when), TARGETS)

    def test_artifact_rejects_guess_at_filename_and_modified_manifest(self):
        with patch.object(publish, "api", return_value="https://storage.example.test/artifact"), \
             patch.object(publish, "https_request") as download:
            download.return_value = self.artifact("Yub-video.mp4", self.video.read_bytes())
            with self.assertRaisesRegex(publish.WorkflowError, "exact MP4"):
                publish.video_file(self.request["source"], self.production, self.temp)
            download.return_value = self.artifact(self.video.name, self.video.read_bytes())
            self.production["episode"] = "other"
            with self.assertRaisesRegex(publish.WorkflowError, "differs from the approved manifest"):
                publish.video_file(self.request["source"], self.production, self.temp)
            self.production["episode"] = "test-video"
            download.return_value = self.artifact(self.video.name, self.video.read_bytes())
            self.assertEqual(publish.video_file(self.request["source"], self.production, self.temp), self.video)

    def test_uploaded_artifact_must_match_the_mp4_sha256(self):
        self.request_path.write_text(json.dumps(self.production))
        with patch.object(publish, "video_file", return_value=self.video):
            publish.verify_artifact(129, self.request_path)
            self.video.write_bytes(b"\x00\x00\x00\x14ftypmp42")
            with self.assertRaisesRegex(publish.WorkflowError, "SHA-256 verification"):
                publish.verify_artifact(129, self.request_path)

    def test_drive_download_uses_exact_id_and_bearer_without_renaming(self):
        data = self.video.read_bytes()
        client = unittest.mock.Mock()
        client.open.return_value = io.BytesIO(data)
        with patch.dict(os.environ, {"GOOGLE_DRIVE_SERVICE_ACCOUNT_JSON": "{}"}), \
             patch.object(drive, "access_token", return_value="test-token"), \
             patch.object(publish, "CLIENT", client):
            result = publish.video_file({"drive_file_id": "file_123"}, self.production, self.temp)
        self.assertEqual(result.name, self.video.name)
        self.assertEqual(result.read_bytes(), data)
        request = client.open.call_args.args[0]
        self.assertEqual(request.full_url, drive.DRIVE_URL + "file_123?alt=media&supportsAllDrives=true")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-token")

    def test_production_manifest_hashes_actual_name_and_prepares_platform_copy(self):
        result = manifest.write(Path("videos/jaguar-xj220/publishing.json"),
                                self.video, self.temp / "production.json")
        self.assertEqual(result["video"], self.production["video"])
        self.assertEqual(result["episode"], "jaguar-xj220")
        self.assertIn("#jaguarxj220", result["publish"]["captions"]["tiktok"])
        self.assertTrue(result["publish"]["captions"]["youtube"].endswith("#Shorts"))
        self.assertEqual(result["publish"]["youtube"]["title"], "Why Jaguar XJ220 buyers took Jaguar to court")


if __name__ == "__main__":
    unittest.main()
