# Publish a YUB short

The production branch is `ccr-e1faef6c-0xpkp7`. A finished short can go from Gemini narration and mixing to an approved TikTok and YouTube Shorts schedule without a manual upload, terminal command or approval tag.

## Produce and preview

1. Put `narration.json` and `publishing.json` in `videos/<episode>/`. Use the [Jaguar publishing brief](../../videos/jaguar-xj220/publishing.json) as an example. Give it a subject and a caption hook, plus the TikTok interaction and commercial disclosure choices and the YouTube audience and synthetic media flags. A YouTube title, longer description and extra hashtags are optional.
2. Call the [shared narration workflow](../../docs/YUB_NARRATION.md#run-in-github-actions) with the picture and music artifact. After mixing, the required packaging action bundles the final MP4 and its `production.json` in `yub-master-<episode>-<run-attempt>`. The workflow downloads the artifact and verifies the exact filename, byte count, SHA-256 and manifest using the Zernio reader before it reports a successful production. The calling workflow and run summary expose the artifact ID, download link and SHA-256. The summary includes the full manifest with TikTok caption and hashtags, and YouTube title and description. Return the verified artifact ID and preview to the owner for every completed production. A local master produced with `tools.yub_narration finish` gets a `<filename>.production.json` sidecar when a publishing brief is present. An existing master can be indexed without rendering or generating narration again with `python -m publishing.zernio.manifest videos/<episode>/publishing.json <finished-mp4> <manifest-output>`.
3. Ask ChatGPT or Codex for the finalized preview and publication copy. Review the exact master, the public TikTok and YouTube Shorts destinations, the title, captions and disclosures. Give explicit approval for both platforms and a London date and time. For example, “I approve this finished Jaguar video and the captions for TikTok and YouTube Shorts. Schedule it for 18 December 2026 at 18:30 London time.” A review or request to generate a video does not authorize publication.

## Schedule from ChatGPT or Codex

After explicit approval, use the authenticated GitHub connector as `YunRah2103` to create a single commit on the production branch changing only `publishing/zernio/request.json`. Use the connector's create/update file capability with the current file SHA for updates, or its atomic Git data operations. Read the branch head before writing. The schedule workflow uses the push event so it can run on the production branch while keeping the default branch untouched. Protected write permissions and the owner-authenticated GitHub push are the credentials behind this mechanism. The workflow can verify GitHub's actor and sender, while the assistant is responsible for obtaining the owner's explicit approval in chat before writing the request. Do not store the owner's chat or a transcript in the repository.

A request has these top-level fields.

| Field | Value |
| --- | --- |
| `approval` | `publish-to-tiktok-and-youtube`, recorded after approval of the exact preview and copy |
| `production` | The full generated manifest object, copied from the artifact or from the verified Drive master's sidecar |
| `source` | `{"artifact_id": 123456789}` for the exact Actions artifact or `{"drive_file_id": "<Drive file ID>"}` for the exact Drive file |
| `scheduled_for` | ISO 8601 London time with seconds and an offset, for example `2026-12-18T18:30:00+00:00` |

Use `+00:00` in GMT or `+01:00` in BST. On the autumn clock-change day, specify the offset when the time occurs twice. The spring clock-change gap is rejected. Allow enough time for the runner and transfer. Scheduling stops if only two minutes remain before submission, since Zernio publishes immediately when it receives a past time. When a time expires before the request can be submitted, report the expiry and wait for a new approved time.

The authorization job accepts a one-parent, request-only commit pushed by the GitHub owner, with an independently green offline test job before it can schedule. Actions opens the artifact by numeric ID and checks its manifest against the approved one, then checks the exact case-sensitive MP4 member, byte count and SHA-256. Drive downloads by file ID and checks the bytes and hash against the approved manifest. The publisher resolves the connected `yub_cars` and `Yub_cars` accounts, verifies TikTok's current public-posting settings, and sends one approved video to Zernio for both platforms. The scheduling result reads the post back and verifies the platform states, account IDs and timestamp.

### Use a private Google Drive master

GitHub Actions artifacts work with the built-in job token and have an expiry. For Drive, a one-time configuration is required. Enable the Drive API for a Google Cloud project, create a service account, and store its key JSON as `GOOGLE_DRIVE_SERVICE_ACCOUNT_JSON` in repository Actions secrets. Give that service account Viewer access to the Drive folder used for finished masters. The runner requests a short-lived read-only OAuth token, so the MP4 can stay private. Give the assistant the finished Drive file or folder through its connected Drive and use the exact file ID when creating the approved request. Keep both the MP4 and its sidecar when retaining a master beyond the artifact's expiry. This integration uses the existing `ZERNIO_API_KEY` and creates no subscription or billing changes.

## Check publication

Open **Actions → Zernio video scheduling** for the request commit and report both platform states separately. A queued or processing state is an acknowledgement from Zernio. A platform is confirmed live once its state is `published`. YouTube can stage a private upload ahead of time and release it at the scheduled hour. TikTok may resolve its public link later.

To refresh after the publication time, ChatGPT or Codex writes a single owner-authenticated commit changing only `publishing/zernio/status.json`. Set `sha256` to the approved master hash and include a fresh `checked_at` ISO timestamp so repeat checks produce separate commits. The job is read-only and reports each platform's status and error category. Full provider error details are in the Zernio dashboard. For a later automatic update in a ChatGPT session with automations available, arrange a read-only check for the approved post after its scheduled time.

### Duplicate prevention and recovery

The approved SHA-256 is a Zernio external ID and idempotency key. Before the upload, an atomic GitHub reservation protects the same hash against concurrent runs and retries. The pipeline creates this internal reservation automatically. Keep it after publication. If a request fails after reservation, first perform a read-only status check and inspect the dashboard. Treat a timeout or missing response after submission as ambiguous. Resolve the original request before releasing a reservation. If one platform failed after the other published, use Zernio's retry for failed platforms on the original post when appropriate.

The authentication workflow runs offline tests and makes read-only account requests with the configured repository secret. Local offline tests run with `python -m unittest discover -s publishing/zernio -v`.

Official references for [GitHub push triggers](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#push), [GitHub artifact downloads](https://docs.github.com/en/rest/actions/artifacts#download-an-artifact), [Drive downloads](https://developers.google.com/workspace/drive/api/guides/manage-downloads), [Zernio media uploads](https://docs.zernio.com/guides/media-uploads), [Zernio scheduling](https://docs.zernio.com/posts/create-post) and [publication status](https://docs.zernio.com/guides/post-lifecycle).
