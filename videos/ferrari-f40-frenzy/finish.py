"""Finish the native Ferrari short with the supplied music and cached Orus take."""

import argparse
import importlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

import numpy as np
from scipy.signal import butter, sosfilt

from titles import write

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
cinematic = importlib.import_module("videos.porsche-959-cinematic.audio")
SR = cinematic.SR
FPS = 30
FRAMES = 666
DURATION = FRAMES / FPS


def ffmpeg(*args):
    subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)],
        check=True,
    )


def effects(t):
    track = np.zeros((len(t), 2))

    def cue(start, sound, gain, pan=0):
        position = round(start * SR)
        sound = sound[:len(t) - position]
        track[position:position + len(sound)] += (
            sound[:, None] * gain * np.sqrt(np.array([1 - pan, 1 + pan]) / 2)
        )

    def texture(duration, low, high):
        time = cinematic.time(duration)
        return cinematic.noise(len(time), low, high) * np.sin(np.pi * time / duration) ** 1.5

    cue(0, cinematic.percussion(.33, 52, 13, 55, 2200), .19)
    cue(1.20, cinematic.percussion(.24, 143, 31, 180, 4600), .15, .18)
    cue(3, texture(4, 110, 1450), .105, -.21)
    for start, pan in ((3.29, -.40), (4.52, .3), (5.45, .2), (6.15, -.25)):
        cue(start, cinematic.percussion(.23, 187, 18, 490, 3800), .092, pan)
    for start in (7, 7.47, 8.28, 11.96, 13.80):
        cue(start, texture(.24, 790, 5400), .13, .23)
    ring = cinematic.time(.37)
    bell = (np.sin(2 * np.pi * 712 * ring) + .28 * np.sin(2 * np.pi * 1036 * ring))
    bell *= np.sin(2 * np.pi * 19 * ring) ** 2 * np.sin(np.pi * ring / .37)
    cue(9, bell, .072, .34)
    cue(9.45, bell, .058, .33)
    cue(14.04, cinematic.percussion(.47, 56, 10, 65, 1500), .22)

    # Four combustion pulses per crank revolution for the Ferrari's V8.
    road = cinematic.time(DURATION - 16.85)
    rpm = np.interp(road, (0, .70, 1.83, 2.02, 2.20, 3.42, 5.35),
                    (2700, 3400, 5600, 5420, 4100, 4900, 6500))
    phase = np.cumsum(rpm / 60 * 4) * (2 * np.pi / SR)
    exhaust = sum(.65 ** harmonic * np.sin(harmonic * phase)
                  for harmonic in range(1, 6))
    spool = np.sin(np.cumsum(1010 + .20 * rpm) * (2 * np.pi / SR))
    motor = .68 * exhaust + .06 * spool + .38 * cinematic.noise(len(road), 95, 1650)
    throttle = np.interp(road, (0, .17, 1.83, 2.10, 2.31, 4.9, 5.35),
                         (0, .78, .96, .31, .78, .94, .65))
    cue(16.85, motor * throttle, .17, .04)
    cue(16.98, texture(5.21, 165, 2920), .10, -.23)
    cue(21.93, cinematic.percussion(.24, 55, 15, 62, 2800), .27)
    return track


def mix(voice_path, music_path, output):
    t = cinematic.time(DURATION)
    voice = cinematic.shared.decode(voice_path, 1)[:len(t), 0]
    music = cinematic.shared.decode(music_path, 2)
    music = music[:len(t)]
    if min(len(music), len(voice)) != len(t):
        raise ValueError("Both audio sources must cover the full picture.")
    voice = sosfilt(butter(2, 77, fs=SR, btype="highpass", output="sos"), voice)
    voice = np.tanh(cinematic.shared.peak(voice, 2.1)) * .79
    music = sosfilt(butter(2, 44, fs=SR, btype="highpass", output="sos"), music, axis=0)
    music = cinematic.shared.peak(music, -7.3)
    energy = sosfilt(butter(2, 11, fs=SR, output="sos"), np.abs(voice))
    duck = np.clip(1 - energy * 2.9, .45, 1)
    music_level = np.interp(t, (0, 3, 7, 12, 16.9, 18.8, 21.78, 22.08),
                            (.88, .69, .85, .77, 1.03, .76, .78, 1.20))
    tail = np.clip((DURATION - t) / .032, 0, 1)
    bed = (music * music_level[:, None] + effects(t)) * duck[:, None]
    stereo = .93 * np.tanh(1.16 * (voice[:, None] + bed * tail[:, None]))
    with wave.open(str(output), "wb") as dest:
        dest.setparams((2, 2, SR, 0, "NONE", ""))
        dest.writeframes((stereo * 32767).astype("<i2").tobytes())


def finish(segments, voice, music, output, inserts=None):
    parts = sorted(segments.rglob("part-*.mp4"), key=lambda path: path.name)
    expected = [f"part-{start:04d}.mp4" for start in range(1, 720, 24)]
    if [part.name for part in parts] != expected:
        raise ValueError("The 30 native Cycles render segments must all be present.")
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        concat = root / "concat.txt"
        concat.write_text("".join(
            "file '" + str(part.resolve()).replace("'", "'\\''") + "'\n" for part in parts
        ))
        captions = root / "captions.ass"
        write(captions)
        soundtrack = root / "mix.wav"
        mix(voice, music, soundtrack)
        grade = (
            "eq=contrast=1.055:brightness=-0.018:saturation=1.08,"
            "eq=brightness=-0.035:contrast=1.08:saturation=1.18:enable='gte(t,17)',"
            f"ass={captions}"
        )
        inputs = ["-f", "concat", "-safe", "0", "-i", concat, "-i", soundtrack]
        picture = ["-map", "0:v:0", "-vf", grade]
        if inserts:
            inputs += ["-i", inserts / "assembly-and-orders.mp4", "-i", inserts / "receipt.mp4"]
            picture = ["-filter_complex", (
                "[2:v]setpts=PTS-STARTPTS+3/TB[assembly];"
                "[3:v]setpts=PTS-STARTPTS+14/TB[receipt];"
                "[0:v][assembly]overlay=eof_action=pass:enable='gte(t,3)*lt(t,12)'[middle];"
                "[middle][receipt]overlay=eof_action=pass:enable='gte(t,14)*lt(t,17)',"
                f"{grade}[video]"
            ), "-map", "[video]"]
        ffmpeg(*inputs, *picture, "-map", "1:a:0",
               "-frames:v", FRAMES, "-t", DURATION,
               "-c:v", "libx264", "-preset", "medium", "-crf", "17",
               "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
               "-colorspace", "bt709", "-color_trc", "bt709",
               "-af", "alimiter=limit=0.87:level=false:latency=true",
               "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", output)
        ffmpeg("-xerror", "-i", output, "-f", "null", "-")
        probe = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(output)
        ]))
        video, audio = probe["streams"]
        if (video["codec_name"], video["width"], video["height"], video["avg_frame_rate"],
                int(video["nb_frames"])) != ("h264", 1080, 1920, "30/1", FRAMES):
            raise ValueError("The master does not match the approved picture format.")
        if audio["codec_name"] != "aac" or audio["channels"] != 2:
            raise ValueError("The master is missing the stereo AAC mix.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("segments", "voice", "music", "output"):
        parser.add_argument(argument, type=Path)
    parser.add_argument("--inserts", type=Path)
    args = parser.parse_args()
    finish(args.segments, args.voice, args.music, args.output, args.inserts)
