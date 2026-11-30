"""Insert the rendered presenter shots while preserving the verified Gemini Orus mix."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from revision import FPS, FRAMES, STYLES, clock, concat, digest, ffmpeg, title_events

SOURCE = "dd3289684153fe60f07cfd28c7d65c47725320ae6b69f8920f982ed5cd62fde6"
CUTS = ((0,36),(36,68),(90,136),(210,270),(420,472),(510,552))


def captions(path, first, end):
    events = []
    for start, stop, style, content in title_events():
        if start == 0 and style == "Display":
            start = 12
        if start < end and stop > first:
            events.append(f"Dialogue: 0,{clock(max(start,first)-first)},"
                          f"{clock(min(stop,end)-first)},{style},,0,0,0,,{content}\n")
    path.write_text(STYLES+"".join(events),encoding="utf-8")


def cut_plan():
    cursor = 0
    for first,end in CUTS:
        if cursor < first:
            yield cursor, first, False
        yield first, end, True
        cursor = end
    yield cursor, FRAMES, False


def audio_hash(path):
    return subprocess.check_output([
        "ffmpeg","-v","error","-i",path,"-map","0:a:0","-c","copy",
        "-f","hash","-hash","sha256","-"
    ],text=True).strip()


def assemble(master, renders, output, step):
    if digest(master) != SOURCE:
        raise ValueError("The source is not the verified YUB 006 picture revision.")
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        clips = []
        for first,end,pickup in cut_plan():
            count = end-first
            path = work/f"cut-{first:04}.mp4"
            if pickup:
                for index,frame in enumerate(range(first,end,step)):
                    (work/f"render-{index:04d}.png").symlink_to((renders/f"{frame:04d}.png").resolve(strict=True))
                inputs = ("-framerate",str(FPS/step),"-i",work/"render-%04d.png")
                caption_path = work/"captions.ass"
                captions(caption_path,first,end)
                filters = ("scale=1080:1920:flags=lanczos:out_color_matrix=bt709,"
                           "format=yuv420p,setsar=1,fps=30,"
                           f"tpad=stop_mode=clone:stop_duration=.1,ass={caption_path}")
            else:
                inputs = ("-ss",f"{first/FPS:.9f}","-threads","4","-i",master)
                filters = "setsar=1"
            ffmpeg(*inputs,"-frames:v",count,"-vf",filters,"-an","-c:v","libx264",
                   "-threads","4","-preset","fast","-crf","16","-pix_fmt","yuv420p",
                   "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",path)
            if pickup:
                for frame in work.glob("render-*.png"):
                    frame.unlink()
            clips.append(path)
        silent = work/"picture.mp4"
        concat(clips,work/"cuts.txt",silent)
        ffmpeg("-i",silent,"-i",master,"-map","0:v","-map","1:a","-c","copy",
               "-movflags","+faststart",output)
    probe = json.loads(subprocess.check_output([
        "ffprobe","-v","error","-show_streams","-of","json",output
    ]))
    video,audio = probe["streams"]
    expected = ("h264",1080,1920,"30/1",FRAMES,"aac",2)
    actual = (video["codec_name"],video["width"],video["height"],video["avg_frame_rate"],
              int(video["nb_frames"]),audio["codec_name"],audio["channels"])
    if actual != expected:
        raise ValueError(f"Unexpected video or audio format: {actual}")
    if audio_hash(master) != audio_hash(output):
        raise ValueError("The original Gemini Orus mix did not survive mastering.")
    ffmpeg("-xerror","-i",output,"-f","null","-")
    print(f"Verified all {FRAMES} picture frames and unchanged stereo mix. SHA-256 {digest(output)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("master","renders","output"):
        parser.add_argument(name,type=Path)
    parser.add_argument("--step",type=int,choices=(1,2,3),default=1)
    assemble(**vars(parser.parse_args()))
