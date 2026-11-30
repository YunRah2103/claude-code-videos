"""Re-edit the existing F40 picture while copying the verified master sound."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

FPS = 30
FRAMES = 666
MIX_SOURCE = "01ffb555eb3ffa1504a069605d6e0103c871b75b8e46539b55ffad51232fe47f"
# The halfway cut within the desk sequence follows the ringing sound already in the mix.
SHOTS = (
    (0, 36, "hero"),
    (36, 90, "cabin"),
    (90, 150, "factory"),
    (150, 210, "engine"),
    (210, 271, "orders"),
    (271, 360, "phone"),
    (360, 420, "sale"),
    (420, 510, "receipt"),
    (510, 600, "road"),
    (600, 666, "road"),
)
INSERTS = {"orders", "phone", "receipt"}
CAR_GRADE = "curves=r='0/0 .24/.218 .65/.644 1/.97':g='0/0 .24/.21 .65/.603 1/.95':b='0/0 .24/.219 .65/.608 1/.962'"
FACTORY_GRADE = "curves=r='0/0 .24/.192 .65/.592 1/.945':g='0/0 .24/.215 .65/.621 1/.965':b='0/0 .24/.235 .65/.657 1/.985'"
SALE_GRADE = "curves=r='0/0 .24/.225 .65/.658 1/.98':g='0/0 .24/.205 .65/.611 1/.951':b='0/0 .24/.195 .65/.577 1/.913'"
ROAD_GRADE = "curves=r='0/0 .24/.207 .65/.615 1/.958':g='0/0 .24/.215 .65/.590 1/.938':b='0/0 .24/.230 .65/.630 1/.965'"
GRADES = {"factory": FACTORY_GRADE, "engine": FACTORY_GRADE, "sale": SALE_GRADE, "road": ROAD_GRADE}
STYLES = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Price,Open Sans ExtraBold,158,&H00F2F1EB,&H00000000,&H60201A15,&H8016100D,-1,0,0,0,86,100,-5,0,1,0,2,7,0,0,0,1
Style: Display,Open Sans ExtraBold,102,&H00F2F1EB,&H00000000,&H60201A15,&H8016100D,-1,0,0,0,90,100,-3,0,1,0,2,7,0,0,0,1
Style: Strap,Open Sans,38,&H00F2F1EB,&H00000000,&H40201A15,&H8016100D,-1,0,0,0,100,100,5,0,1,0,2,7,0,0,0,1
Style: Caption,Open Sans,48,&H00F2F1EB,&H00000000,&H60372B22,&H8016100D,-1,0,0,0,100,100,-1,0,1,1,2,2,0,0,0,1
Style: Note,Open Sans,30,&H00F2F1EB,&H00000000,&H60201A15,&H8016100D,-1,0,0,0,100,100,2,0,1,0,2,7,0,0,0,1
Style: Shape,Open Sans,20,&H003E4DF9,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def title_events():
    def at(style, x, y, message):
        return style, r"{\pos(" + f"{x},{y}" + r")}" + message

    def rule(x, y):
        return at("Shape", x, y, r"{\p1}m 0 0 l 61 0 61 7 0 7{\p0}")

    cues = (
        (0, 90, (rule(80, 209), at("Price", 75, 229, "£1,000,000."),
                 at("Display", 82, 404, r"{\c&H7889FF&}NO CARPETS."))),
        (94, 210, (rule(80, 216), at("Note", 81, 244, "MARANELLO  /  1987"))),
        (166, 210, (at("Display", 78, 291, "400 F40s"), at("Strap", 81, 398, "ORIGINALLY PLANNED"))),
        (210, 360, (rule(80, 215), at("Note", 81, 241, "CINEMATIC RECONSTRUCTION"))),
        (374, 420, (rule(80, 217), at("Note", 81, 243, "FORMULA ONE DRIVER"),
                    at("Display", 77, 286, "NIGEL"), at("Display", 77, 382, "MANSELL"))),
        (420, 510, (rule(80, 215), at("Note", 81, 241, "REPORTED SALE  /  1990"),
                    at("Strap", 82, 295, "CINEMATIC RECONSTRUCTION"))),
        (614, 666, (at("Display", 78, 1375, "STOCK MARKET"),
                    at("Display", 79, 1471, r"{\c&H7889FF&}ON WHEELS."))),
    )
    captions = (
        (94, 113, "Sold for a million pounds."),
        (119, 165, "Three years earlier,"),
        (222, 253, "Demand went crazy."),
        (260, 324, r"Collectors started\Npaying fortunes."),
        (332, 373, "Even a Formula One driver."),
        (451, 510, "Sold his for a million."),
        (510, 549, "Ferrari built a race car"),
        (550, 573, "for the road."),
        (580, 613, "The rich turned it into"),
    )
    for first, end, events in cues:
        for style, content in events:
            yield first, end, style, content
    for first, end, message in captions:
        style, content = at("Caption", 507, 1519, message)
        yield first, end, style, content


def clock(frame):
    centiseconds = round(frame * 100 / FPS)
    seconds, fraction = divmod(centiseconds, 100)
    return f"0:{seconds // 60:02}:{seconds % 60:02}.{fraction:02}"


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y",
                    "-filter_threads", "3", "-filter_complex_threads", "3",
                    *map(str, args)], check=True)


def concat(items, listing, output):
    listing.write_text("".join(f"file '{item.name}'\n" for item in items), encoding="utf-8")
    ffmpeg("-f", "concat", "-safe", "1", "-i", listing, "-map", "0:v:0", "-c", "copy", output)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def edit(segments, stills, master, output):
    if digest(master) != MIX_SOURCE:
        raise ValueError("The soundtrack source differs from the verified YUB 006 master.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        sources = sorted(segments.rglob("part-*.mp4"), key=lambda part: part.name)
        needed = [f"part-{start:04d}.mp4" for start in range(1, FRAMES + 1, 24)]
        lookup = {part.name: part.resolve() for part in sources}
        parts = [work / name for name in needed]
        for part in parts:
            part.symlink_to(lookup[part.name])
        source = work / "source.mp4"
        concat(parts, work / "parts.txt", source)
        edited = []
        for first, end, shot in SHOTS:
            clip = work / f"edit-{first:04d}.mp4"
            captions = work / "captions.ass"
            lines = []
            for start, stop, style, content in title_events():
                if start < end and stop > first:
                    lines.append(f"Dialogue: 0,{clock(max(start,first)-first)},"
                                 f"{clock(min(stop,end)-first)},{style},,0,0,0,,{content}\n")
            captions.write_text(STYLES + "".join(lines), encoding="utf-8")
            count = end - first
            if shot in INSERTS:
                step = .071 / count if shot != "phone" else .054 / count
                scale = (
                    "scale=2160:3840:flags=lanczos:out_color_matrix=bt709,"
                    f"zoompan=z='1.018+on*{step}':x='iw/2-iw/zoom/2':"
                    f"y='ih/2-ih/zoom/2':d={count}:s=1080x1920:fps=30,"
                    "hqdn3d=1.45:1.10:0:0"
                )
                inputs = ("-i", stills / f"{shot}.png")
                grade = "eq=contrast=1.015:saturation=.94"
            else:
                inputs = ("-ss", f"{first/FPS:.9f}", "-threads", "4", "-i", source)
                scale = "hqdn3d=1.15:1.05:2.35:1.65"
                grade = GRADES.get(shot, CAR_GRADE)
            vignette = "vignette=angle=PI/8:eval=init"
            filters = f"{scale},{grade},format=yuv420p,{vignette},setsar=1,ass={captions}"
            ffmpeg(*inputs, "-frames:v", count, "-vf", filters, "-an", "-c:v", "libx264",
                   "-threads", "5", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
                   "-color_primaries", "bt709", "-colorspace", "bt709", "-color_trc", "bt709", clip)
            edited.append(clip)
        picture = work / "revised-picture.mp4"
        concat(edited, work / "edit.txt", picture)
        ffmpeg("-i", picture, "-i", master, "-map", "0:v:0", "-map", "1:a:0",
               "-c", "copy", "-movflags", "+faststart", output)

    attrs = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", output
    ]))
    video, audio = attrs["streams"]
    if (video["codec_name"], video["width"], video["height"], video["avg_frame_rate"],
        int(video["nb_frames"]), audio["codec_name"], audio["channels"]) != (
            "h264", 1080, 1920, "30/1", FRAMES, "aac", 2):
        raise ValueError("Unexpected video or audio format.")
    def audio_hash(candidate):
        return subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", candidate, "-map", "0:a:0", "-c", "copy",
            "-f", "hash", "-hash", "sha256", "-"
        ], text=True).strip()

    original_audio = audio_hash(master)
    if audio_hash(output) != original_audio:
        raise ValueError("The audio packets differ from the verified master.")
    print(f"Verified unchanged stereo mix ({original_audio}).")
    ffmpeg("-xerror", "-i", output, "-f", "null", "-")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("segments", "stills", "master", "output"):
        parser.add_argument(name, type=Path)
    edit(**vars(parser.parse_args()))
