"""R32 two-cut request, executed only behind the existing owner request gate."""
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

from . import publish as service
from .manifest import PLATFORMS, require, sha256, validate

def eligible_tracks(value):
    if isinstance(value, dict):
        if "id" in value and any(key in value for key in ("title","songName","name")):
            yield value
        else:
            for item in value.values():
                yield from eligible_tracks(item)
    elif isinstance(value, list):
        for item in value:
            yield from eligible_tracks(item)

def schedule(request):
    require(request.get("approval") == "publish-to-tiktok-and-youtube", "Explicit approval is required.")
    require("production" not in request and "source" not in request,
            "Approve either a paired request or a single master.")
    pair = request["destinations"]
    require(set(pair) == set(PLATFORMS), "Approve both destinations.")
    consents = request.get("consents", {})
    require(all(consents.get(k) is True for k in ("previewedBothCuts","expressPostingConsent","musicUsageConfirmation")),
            "Owner approval must include preview, express posting and music usage confirmation.")
    music = request["tiktokMusic"]
    require(music == {"country":"GB","musicSoundId":"7496462636009506833","musicSoundVolume":15,"videoOriginalSoundVolume":100},
            "Unsupported R32 native soundtrack or mix.")
    manifests = {p:pair[p]["production"] for p in PLATFORMS}
    names = {"tiktok":"Yub-008-R32-TikTok-clean.mp4","youtube":"Yub-008-R32-Shorts-scored.mp4"}
    for platform, manifest in manifests.items():
        validate(manifest)
        require(manifest["episode"] == "r32-29-for-29" and manifest["video"]["member"] == names[platform],
                "Incorrect episode or cut for destination.")
        require(set(pair[platform]["source"]) == {"artifact_id"}, "Each cut needs its verified artifact.")
    metadata = manifests["tiktok"]["publish"]
    require(metadata == manifests["youtube"]["publish"], "The two artifact manifests disagree.")
    digests = [manifests[p]["video"]["sha256"] for p in PLATFORMS]
    require(len(set(digests)) == 2, "The native and scored cuts must differ.")
    when = service.london_time(request["scheduled_for"])
    binding = hashlib.sha256(json.dumps(request,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    post = service.find_post(binding)
    payload = service.prepare_post(metadata)
    targets = {p["platform"]:p["accountId"] for p in payload["platforms"]}
    if post:
        service.verify_schedule(post,when,targets)
        return
    for digest in digests:
        require(not service.find_post(digest), "A destination cut already has a publication.")
    service.require_future(when)
    catalogue = service.query(service.ZERNIO,f"/accounts/{targets['tiktok']}/tiktok/commercial-music",countryCode="GB")
    require(any(str((row.get("clip") or {}).get("id") or row["id"]) == music["musicSoundId"]
                for row in eligible_tracks(catalogue)), "Approved TikTok clip is unavailable in GB.")
    with tempfile.TemporaryDirectory() as temp:
        files = {}
        for p,manifest in manifests.items():
            folder = Path(temp)/p
            folder.mkdir()
            files[p] = service.video_file(pair[p]["source"],manifest,folder)
            require(sha256(files[p]) == manifest["video"]["sha256"], "Destination MP4 hash mismatch.")
        # Use the legacy per-file namespace too, so a later single-cut request
        # cannot re-submit either film after an uncertain or partial outcome.
        for digest in sorted(digests):
            ref = service.api(service.GITHUB,"/git/refs",payload={"ref":f"refs/tags/zernio-reserved/{digest}",
                              "sha":os.environ["APPROVED_COMMIT"]})
            require(ref, "Existing destination reservation. Reconcile before retry.")
        for dest in payload["platforms"]:
            p = dest["platform"]
            dest["customMedia"] = [{"type":"video","url":service.upload(files[p])}]
            if p == "tiktok":
                dest["platformSpecificData"] = {"musicSoundInfo":{"musicSoundId":music["musicSoundId"],
                    "musicSoundVolume":music["musicSoundVolume"]},"videoOriginalSoundVolume":music["videoOriginalSoundVolume"],
                    "videoMadeWithAi":True}
        payload.update(scheduledFor=when.isoformat(),timezone=service.LONDON.key,externalId=service.external_id(binding))
        checked = service.api(service.ZERNIO,"/tools/validate/post",method="POST",payload=payload)
        require(checked.get("valid") is True and not checked.get("errors"), "Provider rejected the approved configuration.")
        service.require_future(when)
        created = service.api(service.ZERNIO,"/posts",payload=payload,idem=service.external_id(binding))
        identifier = created.get("post",{}).get("_id")
        require(isinstance(identifier,str) and re.fullmatch("[0-9a-fA-F]{24}",identifier), "Uncertain post creation outcome.")
        post = service.find_post(binding)
        require(post and post.get("_id") == identifier, "Unable to reconcile created post.")
        service.verify_schedule(post,when,targets)
