"""Assemble native picture, timed documentary type, and the finished soundtrack."""

from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess

FPS=30
FRAMES=720


def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)
    ]))


def combine(chunks,mix,titles,timing,output):
    parts=sorted(chunks.glob("part-*.mp4"))
    ids=[int(path.stem.split("-")[1]) for path in parts]
    if ids!=list(range(1,721,20)):
        raise ValueError(f"Incomplete rendered picture: {ids}")
    for part in parts:
        picture=probe(part)["streams"][0]
        params=(picture["codec_name"],picture["width"],picture["height"],
                picture["avg_frame_rate"],picture["nb_frames"])
        if params!=("h264",1080,1920,"30/1","20"):
            raise ValueError(f"Unexpected picture segment {part}: {params}")
    concat=chunks/"sequence.ffconcat"
    concat.write_text("ffconcat version 1.0\n"+"".join(f"file '{p.name}'\n" for p in parts))
    opening_last=round(1.97*FPS)-1
    year_start=round((timing["lines"][7]["start"]+.13)*FPS)
    year_end=round(15.58*FPS)-1
    overlays=(f"[0:v][2:v]overlay=enable='between(n,0,{opening_last})'[first];"
              f"[first][3:v]overlay=enable='between(n,{year_start},{year_end})'[picture]")
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","1","-i",str(concat),
                    "-i",str(mix),"-loop","1","-framerate","30","-i",str(titles/"hook.png"),
                    "-loop","1","-framerate","30","-i",str(titles/"year.png"),
                    "-filter_complex_threads","3","-filter_complex",overlays,
                    "-map","[picture]","-map","1:a:0","-t","24","-c:v","libx264","-preset","medium",
                    "-crf","16","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k",
                    "-color_primaries","bt709","-colorspace","bt709","-color_trc","bt709",
                    "-movflags","+faststart",str(output)],check=True)
    result=probe(output)
    video,audio=result["streams"]
    if (video["codec_name"],video["width"],video["height"],video["avg_frame_rate"],
        int(video["nb_frames"]),audio["codec_name"],audio["sample_rate"],audio["channels"],
        float(result["format"]["duration"]))!=("h264",1080,1920,"30/1",FRAMES,"aac","48000",2,24.0):
        raise ValueError("Finished media failed the 24-second 1080×1920 master contract.")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(output),"-f","null","-"],check=True)
    print("Verified 720 native frames, 24.000 seconds, and 48 kHz mixed stereo.")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    for name in ("chunks","mix","titles","timing","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    combine(a.chunks,a.mix,a.titles,json.loads(a.timing.read_text()),a.output)
