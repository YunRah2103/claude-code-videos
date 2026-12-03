"""Validate and assemble cached, numbered YUB picture segments without rerendering."""
import argparse
import json
import subprocess
from pathlib import Path

class AssemblyError(ValueError):
    pass

def plan(root, frames, chunk):
    if chunk <= 0 or frames <= 0 or frames % chunk or frames > 9999:
        raise AssemblyError("Invalid uniform frame grid")
    items = {}
    for path in root.rglob("*.mp4"):
        if path.name in items or not path.is_file() or path.is_symlink():
            raise AssemblyError(f"Duplicate or invalid segment {path.name}")
        items[path.name] = path.resolve()
    expected = [f"{i:04d}.mp4" for i in range(0, frames, chunk)]
    if set(expected) != items.keys():
        raise AssemblyError(f"Missing: {sorted(set(expected)-items.keys())}; unexpected: {sorted(items.keys()-set(expected))}")
    return [items[name] for name in expected]

def check_stream(s, count):
    expected = dict(codec_name="h264", width=1080, height=1920, pix_fmt="yuv420p", r_frame_rate="30/1")
    if any(s.get(k) != v for k, v in expected.items()) or s.get("nb_read_frames") != str(count):
        raise AssemblyError(f"Picture format or frame count mismatch; expected {count} decoded 1080x1920/30 frames: {s}")

def streams(path):
    data = subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_streams","-of","json",str(path)])
    return json.loads(data)["streams"]

def verify(path, count, audio):
    all_streams = streams(path)
    vid = [s for s in all_streams if s.get("codec_type") == "video"]
    aud = [s for s in all_streams if s.get("codec_type") == "audio"]
    if len(vid) != 1 or len(aud) != int(audio) or len(all_streams) != 1+int(audio):
        raise AssemblyError(f"Unexpected streams in {path.name}")
    check_stream(vid[0], count)
    if audio and (aud[0].get("codec_name") != "aac" or aud[0].get("sample_rate") != "48000" or abs(float(aud[0]["duration"])-count/30) > 0.08):
        raise AssemblyError(f"Audio codec, rate, or duration mismatch in {path.name}")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-"],check=True)

def assemble(root, frames, chunk, output):
    parts = plan(root, frames, chunk)
    for part in parts:
        verify(part,chunk,False)
    concat = output.with_suffix(".ffconcat")
    def quoted(p):
        return "'" + str(p).replace("'","'\\''") + "'"
    concat.write_text("ffconcat version 1.0\n" + "".join(f"file {quoted(p)}\n" for p in parts))
    subprocess.run(["ffmpeg","-v","error","-xerror","-y","-f","concat","-safe","0","-i",str(concat),"-map","0:v:0","-c:v","copy",str(output)],check=True)
    verify(output,frames,False)

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("assemble")
    a.add_argument("parts",type=Path); a.add_argument("frames",type=int); a.add_argument("chunk",type=int); a.add_argument("output",type=Path)
    c=sub.add_parser("verify-final")
    c.add_argument("file",type=Path); c.add_argument("frames",type=int)
    n=p.parse_args()
    if n.command=="assemble": assemble(n.parts,n.frames,n.chunk,n.output)
    else: verify(n.file,n.frames,True)
