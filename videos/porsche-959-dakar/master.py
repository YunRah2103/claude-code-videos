"""Encode and validate the native Dakar picture with the approved soundtrack."""

from argparse import ArgumentParser
import importlib
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from titles import write

previous = importlib.import_module("videos.porsche-959-cinematic.master")
FRAMES = 690
PART = 23


def assemble(chunks, soundtrack, output):
    parts = sorted(chunks.glob("part-*.mp4"))
    starts = [int(path.stem.split("-")[1]) for path in parts]
    if starts != list(range(1,FRAMES+1,PART)):
        raise ValueError(f"Incomplete Dakar render: {starts}")
    for path in parts:
        video = previous.probe(path)["streams"][0]
        if (video["width"], video["height"], video["avg_frame_rate"], video["nb_frames"]) != (
                1080, 1920, "30/1", str(PART)):
            raise ValueError(f"Unexpected picture format in {path}")
    concat = chunks/"dakar.ffconcat"
    concat.write_text("ffconcat version 1.0\n"+"".join(f"file '{part.name}'\n" for part in parts))
    # Run FFmpeg in the chunk directory so the subtitle path needs no filter escaping.
    write(chunks/"dakar.ass")
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","1","-i",concat.name,
        "-i",str(soundtrack.resolve()),"-map","0:v:0","-map","1:a:0","-vf","ass=dakar.ass",
        "-r","30","-frames:v",str(FRAMES),"-t","23","-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p",
        "-color_primaries","bt709","-colorspace","bt709","-color_trc","bt709",
        "-c:a","aac","-b:a","256k","-movflags","+faststart",str(output.resolve())],
        cwd=chunks,check=True)
    result = previous.probe(output)
    video,audio = result["streams"]
    if (video["codec_name"], video["width"], video["height"], video["avg_frame_rate"],
        int(video["nb_frames"]), audio["codec_name"], audio["sample_rate"], audio["channels"],
        float(result["format"]["duration"])) != ("h264",1080,1920,"30/1",FRAMES,"aac","48000",2,23.0):
        raise ValueError("Dakar master must contain 690 native frames and 23 seconds of stereo audio.")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(output),"-f","null","-"],check=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("chunks","soundtrack","output"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    assemble(args.chunks,args.soundtrack,args.output)
