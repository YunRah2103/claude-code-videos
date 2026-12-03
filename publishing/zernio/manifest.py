"""Create and validate the publication manifest for a finished YUB master."""

import argparse
import hashlib
import json
import re
from pathlib import Path

MAX_BYTES = 4_000_000_000
PLATFORMS = ("tiktok", "youtube")
INTERACTIONS = ("allow_comment", "allow_duet", "allow_stitch")
ACCOUNTS = {"tiktok": "yub_cars", "youtube": "Yub_cars"}
MANIFEST_NAME = "production.json"


class WorkflowError(ValueError):
    pass


def require(test, message):
    if not test:
        raise WorkflowError(message)


def sha256(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def is_digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value)


def mp4_name(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._-]*\.mp4", value, re.I)


def validate_metadata(metadata):
    require(metadata["accounts"] == ACCOUNTS, "Publication targets must be the YUB accounts.")
    for platform, limit in (("tiktok", 2200), ("youtube", 5000)):
        caption = metadata["captions"][platform]
        require(isinstance(caption, str) and 0 < len(caption.strip()) <= limit,
                f"The {platform} caption exceeds its limit or is missing.")
    youtube = metadata["youtube"]
    require(isinstance(youtube["title"], str) and 0 < len(youtube["title"].strip()) <= 100
            and type(youtube["madeForKids"]) is bool
            and type(youtube["containsSyntheticMedia"]) is bool,
            "Supply a YouTube title and explicit audience and synthetic media settings.")
    tiktok = metadata["tiktok"]
    require(all(type(tiktok.get(field)) is bool for field in INTERACTIONS),
            "Set all three TikTok interaction options explicitly.")
    require(tiktok["commercialContentType"] in ("none", "brand_organic", "brand_content"),
            "Set the TikTok commercial content disclosure.")


def validate(manifest):
    require(type(manifest["version"]) is int and manifest["version"] == 1
            and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", manifest["episode"]),
            "Use a version 1 production manifest with a valid episode slug.")
    video = manifest["video"]
    require(mp4_name(video["member"]) and is_digest(video["sha256"])
            and type(video["bytes"]) is int and 12 <= video["bytes"] <= MAX_BYTES,
            "The production manifest must identify one MP4 by exact filename, byte count and SHA-256.")
    validate_metadata(manifest["publish"])


def check_mp4(path):
    require(path.is_file() and mp4_name(path.name) and 12 <= path.stat().st_size <= MAX_BYTES,
            "Select an MP4 file within 4 GB.")
    with path.open("rb") as media:
        require(media.read(12)[4:8] == b"ftyp", "The selected file lacks an MP4 header.")


def metadata(brief):
    subject, hook = brief["subject"].strip(), brief["hook"].strip()
    require(subject and hook, "Supply the episode subject and caption hook.")
    title = brief.get("youtube_title", hook if subject.casefold() in hook.casefold()
                      else f"{subject} | {hook}").strip()
    if "youtube_title" not in brief and len(title) > 100:
        title = subject[:100].strip()
    tags = brief.get("hashtags", [])
    if not brief.get("exact_hashtags", False):
        tags = [re.sub(r"[^a-z0-9]", "", subject.lower()), *tags, "cars", "cartok"]
    tags = [tag.lstrip("#").lower() for tag in tags]
    require(all(re.fullmatch(r"[a-z0-9_]{1,70}", tag) for tag in tags),
            "Use letters, numbers or underscores for hashtags.")
    hashtags = " ".join(f"#{tag}" for tag in dict.fromkeys(tags))
    description = brief.get("description", hook).strip()
    tiktok_caption = f"{hook} {hashtags}"
    if credit := brief.get("tiktok_credit"):
        tiktok_caption += "\n\n" + credit.strip()
    return {
        "accounts": ACCOUNTS,
        "captions": {"tiktok": tiktok_caption, "youtube": f"{description}\n\n{hashtags} #Shorts"},
        "tiktok": brief["tiktok"],
        "youtube": {**brief["youtube"], "title": title},
    }


def write(brief_path, video, output):
    check_mp4(video)
    brief = json.loads(brief_path.read_text(encoding="utf-8"))
    manifest = {
        "version": 1,
        "episode": brief_path.parent.name,
        "video": {"member": video.name, "bytes": video.stat().st_size, "sha256": sha256(video)},
        "publish": metadata(brief),
    }
    validate(manifest)
    output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        write(args.brief, args.video, args.output)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.exit(1, f"Production manifest failed: {error}\n")


if __name__ == "__main__":
    main()
