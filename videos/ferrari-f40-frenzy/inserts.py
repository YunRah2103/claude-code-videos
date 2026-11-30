"""Build the revised factory and sales inserts from sparse native Blender frames."""

import argparse
from pathlib import Path
import tempfile

from finish import ffmpeg


GROUPS = {
    "assembly-and-orders": ((91, 151), (151, 211), (211, 271), (271, 361)),
    "receipt": ((421, 511),),
}


def build(frames, output):
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for name, shots in GROUPS.items():
            encoded = []
            for first, end in shots:
                shot = root / str(first)
                shot.mkdir()
                for index, source in enumerate(range(first, end, 3)):
                    (shot / f"{index:03d}.png").symlink_to((frames / f"{source:04d}.png").resolve(strict=True))
                clip = shot.with_suffix(".mp4")
                ffmpeg("-framerate", "10", "-i", shot / "%03d.png",
                       "-vf", "tpad=stop_mode=clone:stop_duration=0.35,"
                       "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir,"
                       "scale=1080:1920:flags=lanczos:out_color_matrix=bt709,setsar=1",
                       "-frames:v", end - first, "-an", "-c:v", "libx264", "-preset", "fast",
                       "-crf", "17", "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
                       "-colorspace", "bt709", "-color_trc", "bt709", clip)
                encoded.append(clip)
            timeline = root / "concat.txt"
            timeline.write_text("".join(f"file '{clip}'\n" for clip in encoded))
            ffmpeg("-f", "concat", "-safe", "0", "-i", timeline, "-c", "copy",
                   output / f"{name}.mp4")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.frames, args.output)
