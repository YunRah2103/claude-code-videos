"""Lift the Dakar mix for phone playback and stream-copy the verified picture."""

import argparse
import json
from pathlib import Path
import subprocess


def level(source, destination):
    presence = "equalizer=f=2600:t=q:w=1.05:g=1.7"
    target = "loudnorm=I=-11:TP=-1.6:LRA=6"
    measure = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(source), "-map", "0:a:0",
         "-af", f"{presence},{target}:print_format=json", "-f", "null", "-"],
        check=True, capture_output=True, text=True,
    )
    section = measure.stderr
    values = json.loads(section[section.rfind("{"):section.rfind("}")+1])
    print(f"Source loudness after vocal presence EQ: {values['input_i']} LUFS.")
    fields = {"I": "input_i", "TP": "input_tp", "LRA": "input_lra", "thresh": "input_thresh"}
    measured = ":".join(f"measured_{name}={values[key]}" for name, key in fields.items())
    filter_graph = f"{presence},{target}:{measured}:offset={values['target_offset']},aresample=48000,asetpts=N/SR/TB,atrim=end=23"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(source), "-map", "0:v:0", "-map", "0:a:0",
         "-c:v", "copy", "-af", filter_graph, "-c:a", "aac", "-ar", "48000", "-b:a", "320k",
         "-movflags", "+faststart", str(destination)], check=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    level(args.source, args.destination)
