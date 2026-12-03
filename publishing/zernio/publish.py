"""Schedule an owner-approved MP4 and check its Zernio publication status."""

import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import drive
from .manifest import (
    INTERACTIONS, MANIFEST_NAME, MAX_BYTES, PLATFORMS, WorkflowError,
    check_mp4, is_digest, require, sha256, validate,
)

ZERNIO = "https://zernio.com/api/v1"
GITHUB = "https://api.github.com/repos/YunRah2103/claude-code-videos"
LONDON = ZoneInfo("Europe/London")
ACTIVE = {"pending", "processing", "uploading"}
POST_ACTIVE = {"scheduled", "publishing"}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


CLIENT = urllib.request.build_opener(NoRedirect())


def safe_code(value):
    if isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", value):
        return value
    return "unknown"


def report(message):
    for variable in ("ZERNIO_API_KEY", "GH_TOKEN", "GOOGLE_DRIVE_SERVICE_ACCOUNT_JSON"):
        secret = os.getenv(variable)
        if secret:
            message = message.replace(secret, "[redacted]")
    print(message, flush=True)
    if summary := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as output:
            print(message, file=output)


def api(base, path, *, payload=None, idem=None, method=None):
    github = base == GITHUB
    variable = "GH_TOKEN" if github else "ZERNIO_API_KEY"
    token = os.getenv(variable)
    require(token, f"{variable} is unavailable.")
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    if github:
        headers.update(Accept="application/vnd.github+json", **{"X-GitHub-Api-Version": "2022-11-28"})
    if payload is not None:
        headers["Content-Type"] = "application/json"
    if idem:
        headers["Idempotency-Key"] = idem
    request = urllib.request.Request(
        base + path, headers=headers, method=method,
        data=json.dumps(payload).encode() if payload is not None else None,
    )
    service = "GitHub" if github else "Zernio"
    try:
        with CLIENT.open(request, timeout=45) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        with error:
            if github and error.code == 302 and path.endswith("/zip"):
                return error.headers.get("Location")
            if github and error.code == 422 and path == "/git/refs":
                return None
            try:
                code = safe_code(json.loads(error.read(8192)).get("code"))
            except (ValueError, AttributeError, OSError):
                code = "unknown"
        raise WorkflowError(f"{service} API returned HTTP {error.code} ({code}).") from None
    except (OSError, ValueError):
        raise WorkflowError(f"{service} API connection or response failed.") from None


def query(base, path, **params):
    return api(base, path + "?" + urllib.parse.urlencode(params))


def london_time(value):
    require(isinstance(value, str) and re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}[+-][0-9]{2}:[0-9]{2}", value
    ), "scheduled_for must include seconds and a London UTC offset.")
    try:
        result = datetime.fromisoformat(value)
        local = result.astimezone(LONDON)
    except (ValueError, OverflowError):
        raise WorkflowError("scheduled_for is not a valid date.") from None
    require(local.replace(tzinfo=None) == result.replace(tzinfo=None)
            and local.utcoffset() == result.utcoffset(),
            "scheduled_for has an invalid London clock time or UTC offset.")
    return local


def require_future(when):
    # Zernio treats a past scheduledFor as a request to publish immediately.
    require(when.astimezone(UTC) > datetime.now(UTC) + timedelta(minutes=2),
            "The London publication time must still be more than two minutes away.")


def https_request(url, method, *, data=None, headers=None, zernio_upload=False):
    require(isinstance(url, str), "The storage URL is missing.")
    parsed = urllib.parse.urlsplit(url)
    require(parsed.scheme == "https" and parsed.hostname and not parsed.username
            and not parsed.password and parsed.port in (None, 443),
            "The storage URL must use HTTPS without credentials.")
    if zernio_upload:
        require(parsed.hostname.endswith((".r2.cloudflarestorage.com", ".zernio.com")),
                "Zernio returned an unexpected storage domain.")
    request = urllib.request.Request(url, method=method, data=data, headers=headers or {})
    try:
        return CLIENT.open(request, timeout=90)
    except urllib.error.HTTPError as error:
        error.close()
        raise WorkflowError(f"Storage {method} returned HTTP {error.code}.") from None
    except OSError:
        raise WorkflowError(f"Storage {method} failed.") from None


def copy_limited(source, destination, limit):
    size = 0
    with destination.open("wb") as output:
        while chunk := source.read(1024 * 1024):
            size += len(chunk)
            require(size <= limit, "The MP4 or artifact exceeds the size limit.")
            output.write(chunk)


def video_file(source, production, temp):
    video = production["video"]
    path = temp / video["member"]
    if set(source) == {"drive_file_id"}:
        with drive.open_video(CLIENT, source["drive_file_id"]) as response:
            copy_limited(response, path, video["bytes"])
    else:
        require(set(source) == {"artifact_id"}
                and type(source["artifact_id"]) is int and source["artifact_id"] > 0,
                "Supply one GitHub artifact ID or one Google Drive file ID.")
        artifact_id = source["artifact_id"]
        zip_url = api(GITHUB, f"/actions/artifacts/{artifact_id}/zip")
        archive = temp / "artifact.zip"
        with https_request(zip_url, "GET") as response:
            copy_limited(response, archive, MAX_BYTES + 10_000_000)
        with zipfile.ZipFile(archive) as bundle:
            names = bundle.namelist()
            require(names.count(MANIFEST_NAME) == 1 and names.count(video["member"]) == 1,
                    "The artifact must contain the approved manifest and exact MP4 filename once each.")
            require(bundle.getinfo(MANIFEST_NAME).file_size <= 32_768,
                    "The artifact production manifest is too large.")
            require(json.loads(bundle.read(MANIFEST_NAME)) == production,
                    "The artifact production manifest differs from the approved manifest.")
            member = bundle.getinfo(video["member"])
            require(not member.is_dir() and member.file_size == video["bytes"],
                    "The artifact MP4 byte count differs from the approved manifest.")
            with bundle.open(member) as data:
                copy_limited(data, path, video["bytes"])
    check_mp4(path)
    require(path.stat().st_size == video["bytes"], "The MP4 byte count differs from the approved manifest.")
    return path


def account_id(platform, selector):
    params = {"platform": platform, "status": "connected", "excludeHidden": "true", "limit": 100}
    seen = set()
    matches = []
    while True:
        result = query(ZERNIO, "/accounts", **params)
        for account in result["accounts"]:
            names = (account.get("_id"), account.get("username"), account.get("displayName"),
                     account.get("platformUserId"))
            if account["platform"] == platform and any(
                isinstance(name, str) and name.lstrip("@").casefold() == selector.casefold()
                for name in names
            ):
                matches.append(account["_id"])
        cursor = (result.get("pagination") or {}).get("nextCursor")
        if not cursor:
            break
        require(cursor not in seen, f"Zernio returned a repeated cursor for {platform}.")
        seen.add(cursor)
        params["cursor"] = cursor
    require(len(matches) == 1,
            f"Expected one exact connected {platform} account for the approved YUB handle.")
    require(isinstance(matches[0], str) and re.fullmatch(r"[0-9a-fA-F]{24}", matches[0]),
            f"Zernio returned an invalid {platform} account ID.")
    return matches[0]


def prepare_post(manifest):
    captions = manifest["captions"]
    youtube = manifest["youtube"]
    tiktok = manifest["tiktok"]
    targets = {platform: account_id(platform, manifest["accounts"][platform])
               for platform in PLATFORMS}
    info = query(ZERNIO, f"/accounts/{targets['tiktok']}/tiktok/creator-info", mediaType="video")
    require("PUBLIC_TO_EVERYONE" in {option["value"] for option in info["privacyLevels"]},
            "TikTok is not currently offering public video posting for this account.")
    require(info.get("creator", {}).get("canPostMore") is not False,
            "TikTok reports that this creator cannot post more right now.")
    commercial = tiktok["commercialContentType"]
    require(commercial == "none" or commercial in
            {option["value"] for option in info.get("commercialContentTypes", [])},
            "TikTok does not offer the approved commercial content setting for this account.")
    interactions = info.get("postingLimits", {}).get("interactionSettings", {})
    for field in INTERACTIONS:
        require(not tiktok[field] or (interactions.get(field) or {}).get("enabled") is True,
                f"TikTok disallows the approved {field} setting.")
    settings = {field: tiktok[field] for field in INTERACTIONS}
    settings.update(privacy_level="PUBLIC_TO_EVERYONE", content_preview_confirmed=True,
                    express_consent_given=True)
    if commercial != "none":
        settings["commercialContentType"] = commercial
    return {
        "content": captions["tiktok"],
        "platforms": [
            {"platform": "tiktok", "accountId": targets["tiktok"]},
            {"platform": "youtube", "accountId": targets["youtube"],
             "customContent": captions["youtube"],
             "platformSpecificData": {"visibility": "public", "title": youtube["title"],
                                      "madeForKids": youtube["madeForKids"],
                                      "containsSyntheticMedia": youtube["containsSyntheticMedia"]}},
        ],
        "tiktokSettings": settings,
    }


def upload(video):
    media = api(ZERNIO, "/media/presign", payload={
        "filename": video.name, "contentType": "video/mp4",
        "size": video.stat().st_size,
    })
    with video.open("rb") as data:
        headers = {"Content-Type": "video/mp4", "Content-Length": str(video.stat().st_size)}
        with https_request(media["uploadUrl"], "PUT", data=data, headers=headers, zernio_upload=True):
            pass
    return media["publicUrl"]


def external_id(digest):
    return "yub-sha256-" + digest


def find_post(digest):
    result = query(ZERNIO, "/posts", externalId=external_id(digest), limit=2, view="summary")
    posts = result["posts"]
    require(len(posts) <= 1, "Zernio already contains multiple posts for this MP4 hash.")
    return posts[0] if posts else None


def status(digest):
    post = find_post(digest)
    require(post, "Zernio has no post for this MP4 hash.")
    report_post(post)


def report_post(post):
    post_status = safe_code(post.get("status"))
    report(f"Zernio post status: {post_status}.")
    failed = post_status not in POST_ACTIVE | {"published"}
    platform_statuses = set()
    for platform in PLATFORMS:
        entries = [entry for entry in post["platforms"] if entry["platform"] == platform]
        if len(entries) != 1:
            report(f"{platform}: missing or ambiguous in the Zernio response.")
            failed = True
            continue
        entry = entries[0]
        platform_status = safe_code(entry.get("status"))
        platform_statuses.add(platform_status)
        category = entry.get("errorCategory")
        message = f"{platform}: {platform_status}."
        if category or entry.get("errorMessage"):
            message += f" Zernio reports an error ({safe_code(category)}). See the Zernio dashboard for details."
            failed = True
        report(message)
        failed |= platform_status not in ACTIVE | {"published"}
    require(len(post["platforms"]) == len(PLATFORMS), "Zernio returned unexpected publication destinations.")
    require(not failed, "One or more platform publications failed or could not be verified.")
    return platform_statuses


def verify_schedule(post, when, targets):
    statuses = report_post(post)
    require(post.get("status") == "scheduled" and statuses <= ACTIVE,
            "Zernio did not confirm a future schedule for both platforms.")
    actual = {entry["platform"]: entry.get("accountId") for entry in post["platforms"]}
    require(actual == targets, "Zernio reported destinations different from the approved YUB accounts.")
    for entry in post["platforms"]:
        recorded = datetime.fromisoformat(entry.get("scheduledFor") or post["scheduledFor"])
        require(recorded.tzinfo is not None and recorded.astimezone(UTC) == when.astimezone(UTC),
                "Zernio reported a publication time different from the approved London time.")
    report(f"Zernio confirmed TikTok and YouTube are scheduled for {when.isoformat()} Europe/London.")


def schedule(request_path):
    request = json.loads(request_path.read_text(encoding="utf-8"))
    require(request["approval"] == "publish-to-tiktok-and-youtube",
            "The request must record the owner's explicit public scheduling approval.")
    if "destinations" in request:
        from . import paired
        return paired.schedule(request)
    production = request["production"]
    validate(production)
    when = london_time(request["scheduled_for"])
    digest = production["video"]["sha256"]
    if existing := find_post(digest):
        report("This MP4 already has a Zernio post. No upload was attempted.")
        report_post(existing)
        require(existing.get("status") == "scheduled"
                and datetime.fromisoformat(existing["scheduledFor"]).astimezone(UTC) == when.astimezone(UTC),
                "The existing post is not scheduled for the newly requested time.")
        return
    require_future(when)
    with tempfile.TemporaryDirectory() as directory:
        video = video_file(request["source"], production, Path(directory))
        require(sha256(video) == digest, "The MP4 does not match the approved SHA-256.")
        payload = prepare_post(production["publish"])
        require_future(when)
        ref = api(GITHUB, "/git/refs", payload={"ref": f"refs/tags/zernio-reserved/{digest}",
                                                "sha": os.environ["APPROVED_COMMIT"]})
        require(ref, "GitHub declined the upload reservation. Check for an existing reservation "
                "and look up this MP4 in Zernio before any retry.")
        report(f"Reserved MP4 SHA-256 {digest}.")
        media_url = upload(video)
        require_future(when)
        payload.update(
            scheduledFor=when.isoformat(), timezone=LONDON.key,
            externalId=external_id(digest),
            mediaItems=[{"type": "video", "url": media_url}],
        )
        created = api(ZERNIO, "/posts", payload=payload, idem=external_id(digest))
        post_id = created.get("post", {}).get("_id")
        require(isinstance(post_id, str) and re.fullmatch(r"[0-9a-fA-F]{24}", post_id),
                "Zernio did not return a valid post ID. Check status before retrying.")
        report(f"Zernio post ID: {post_id}.")
        post = find_post(digest)
        require(post and post.get("_id") == post_id,
                "Zernio did not return the new post on read-back. Check status before retrying.")
        targets = {entry["platform"]: entry["accountId"] for entry in payload["platforms"]}
        verify_schedule(post, when, targets)


def verify_artifact(artifact_id, manifest_path):
    production = json.loads(manifest_path.read_text(encoding="utf-8"))
    validate(production)
    with tempfile.TemporaryDirectory() as directory:
        video = video_file({"artifact_id": artifact_id}, production, Path(directory))
        require(sha256(video) == production["video"]["sha256"],
                "The downloaded artifact MP4 fails SHA-256 verification.")
    report(f"Artifact {artifact_id} passed Zernio's manifest, filename, byte count and SHA-256 checks.")


def main():
    try:
        command, *arguments = sys.argv[1:]
        if command == "verify-artifact":
            artifact_id, manifest_path = arguments
            verify_artifact(int(artifact_id), Path(manifest_path))
            return 0
        argument, = arguments
        if command == "schedule":
            schedule(Path(argument))
        elif command == "status":
            digest = json.loads(Path(argument).read_text(encoding="utf-8"))["sha256"]
            require(is_digest(digest), "Status requires the lowercase SHA-256 of the approved MP4.")
            status(digest)
        else:
            raise WorkflowError("Invalid publishing command.")
    except WorkflowError as error:
        report(str(error))
        return 1
    except (KeyError, TypeError, ValueError, AttributeError, OSError, zipfile.BadZipFile):
        report("Invalid manifest, artifact, or API response. Check the workflow inputs and Zernio dashboard.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
