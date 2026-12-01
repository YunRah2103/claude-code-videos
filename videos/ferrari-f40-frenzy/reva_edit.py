"""Master the Rev A picture, score and publishing-ready portrait export."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np
from scipy.signal import butter, sosfilt

from finish import SR, cinematic, effects
from reva_timeline import FPS, FRAMES, SHOTS
from revision import STYLES, clock, concat, digest, ffmpeg

DURATION = FRAMES / FPS


def titles(path):
    events = []

    def add(start, end, style, text):
        events.append(f"Dialogue: 0,{clock(round(start*FPS))},{clock(round(end*FPS))},"
                      f"{style},,0,0,0,,{text}\n")

    add(0, 3.80, "Price", r"{\pos(77,226)\fad(35,90)}£1,000,000")
    add(.77, 3.80, "Display", r"{\pos(81,400)\c&H7889FF&\fad(55,90)}NO CARPETS")
    add(6.26, 8.86, "Note", r"{\pos(81,236)\fad(90,120)}MARANELLO  /  1987")
    add(8.86, 10.55, "Display", r"{\pos(76,264)\fad(90,100)}400")
    add(8.86, 10.55, "Strap", r"{\pos(81,369)\fad(90,100)}ORIGINALLY PLANNED")
    add(10.60, 13.96, "Note", r"{\pos(81,220)}CINEMATIC RECONSTRUCTION")
    add(14, 16.4, "Note", r"{\pos(81,220)\fad(80,115)}NIGEL MANSELL")
    add(16.45, 18.28, "Note", r"{\pos(81,220)}REPORTED SALE  /  1990")
    add(16.45, 18.28, "Display", r"{\pos(77,270)\c&H7889FF&\fad(80,120)}£1,000,000")
    add(16.45, 18.28, "Note", r"{\pos(81,388)}CINEMATIC RECONSTRUCTION")
    add(22.31, 25.10, "Display", r"{\pos(78,1375)\fad(110,90)}STOCK MARKET")
    add(23.33, 25.10, "Display", r"{\pos(79,1471)\c&H7889FF&\fad(85,90)}ON WHEELS")
    add(0, 25.10, "Note", r"{\an9\pos(1000,1770)\alpha&H32&}yub_cars")
    for start, end, words in (
        (2.43,4.14,"Sold for a million pounds."),
        (4.29,6.17,"Ferrari launched the F40"),
        (6.17,7.36,"in 1987."),
        (7.41,9.45,"And originally planned around 400."),
        (9.60,11.02,"Then demand went crazy."),
        (11.15,12.50,r"Collectors started paying"),
        (12.50,13.80,"insane money."),
        (13.87,15.39,"And Nigel Mansell’s F40"),
        (15.39,17.22,"reportedly sold for a million"),
        (17.25,18.29,"in 1990."),
        (18.44,20.18,"Ferrari built a race car"),
        (20.18,20.91,"for the road."),
        (21.05,22.30,"The rich turned it into a"),
    ):
        add(start,end,"Caption",r"{\pos(540,1538)}"+words)
    path.write_text(STYLES+"".join(events),encoding="utf-8")


def soundtrack(voice_path, music_path, out):
    t = cinematic.time(DURATION)
    voice = cinematic.shared.decode(voice_path, 1)[:len(t), 0]
    music = cinematic.shared.decode(music_path, 2)
    if len(voice) < len(t) - round(.05*SR) or not len(music):
        raise ValueError("Rev A needs the conformed narration track and a music bed.")
    voice = np.pad(voice, (0,len(t)-len(voice)))
    if len(music) < len(t):
        # Extend the supplied track with a short equal-power crossfade.
        original = music.copy()
        seam = min(round(.62*SR), len(original)//3)
        if not seam:
            raise ValueError("The music source is too short to loop.")
        w = np.linspace(0,np.pi/2,seam)[:,None]
        while len(music) < len(t):
            music = np.concatenate((music[:-seam], music[-seam:]*np.cos(w)+original[:seam]*np.sin(w),
                                    original[seam:]))
    music = music[:len(t)]
    voice = sosfilt(butter(2, 78, fs=SR, btype="highpass", output="sos"), voice)
    voice = np.tanh(cinematic.shared.peak(voice, 2.8)) * .82
    music = sosfilt(butter(2, 44, fs=SR, btype="highpass", output="sos"), music, axis=0)
    music = cinematic.shared.peak(music, -10.0)
    envelope = sosfilt(butter(2, 8, fs=SR, output="sos"), np.abs(voice))
    duck = np.clip(1 - envelope*2.7,.49,1)
    fade = np.clip((DURATION-t)/2.05,0,1)**1.4
    music *= (duck*fade)[:,None]

    # Re-time the original warehouse hits, telephone ring and engine pass to this cut.
    source = effects(cinematic.time(22.2))
    cues = np.interp(t,(0,1.6,4.15,7.1,10.6,12.17,13.30,16.45,18.30,20,24.32,25.1),
                     (0,1.20,3,6.93,7.0,8.35,9.04,14.04,16.85,18.4,21.93,22.2))
    original = np.arange(len(source))/SR
    fx = np.column_stack([np.interp(cues,original,channel,right=0) for channel in source.T])
    fx *= (.82*np.clip((DURATION-t)/.55,0,1))[:,None]
    mix = .93 * np.tanh(1.19*(voice[:,None]+music+fx))
    with wave.open(str(out),"wb") as file:
        file.setparams((2,2,SR,0,"NONE",""))
        file.writeframes(np.rint(mix*32767).astype("<i2").tobytes())


def encode(frames, output, first, last, step):
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        for index, frame in enumerate(range(first,last,step)):
            (work/f"{index:04d}.png").symlink_to((frames/f"{frame:04d}.png").resolve(strict=True))
        filters = ("scale=1080:1920:flags=lanczos:out_color_matrix=bt709,"
                   "hqdn3d=.65:.55:1.04:.75,format=yuv420p,setsar=1,fps=30,"
                   "tpad=stop_mode=clone:stop=3")
        ffmpeg("-framerate",FPS/step,"-i",work/"%04d.png","-frames:v",last-first,
               "-vf",filters,"-an","-c:v","libx264","-threads",4,"-preset","fast",
               "-crf",14,"-color_primaries","bt709","-colorspace","bt709",
               "-color_trc","bt709",output)


def assemble(parts, output, *, voice=None, music=None, mix_source=None):
    # Every rendered segment carries its start and end frames in the filename.
    clips = sorted(parts.glob("*.mp4"))
    cursor = 0
    for clip in clips:
        first,last = map(int,clip.stem.split("-"))
        if cursor != first or not any(a<=first<last<=b for a,b,_,_ in SHOTS.values()):
            raise ValueError(f"Unexpected segment range {clip.name} after frame {cursor}.")
        cursor = last
    if cursor != FRAMES:
        raise ValueError(f"Picture ends at frame {cursor}; expected {FRAMES}.")
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        for clip in clips:
            (work/clip.name).symlink_to(clip.resolve())
        concat([work/clip.name for clip in clips],work/"parts.txt",work/"picture.mp4")
        titles(work/"titles.ass")
        if mix_source is None:
            mix_source = work/"stereo.wav"
            soundtrack(voice,music,mix_source)
            audio_options = ("-af","alimiter=limit=0.90:level=false:latency=true",
                             "-c:a","aac","-b:a",256_000)
        else:
            audio_options = ("-c:a","copy")
        ffmpeg("-i",work/"picture.mp4","-i",mix_source,"-vf",f"ass={work/'titles.ass'}",
               "-map","0:v","-map","1:a","-frames:v",FRAMES,"-t",DURATION,"-c:v","libx264",
               "-threads",5,"-preset","fast","-crf",16,"-pix_fmt","yuv420p",
               "-color_primaries","bt709","-colorspace","bt709","-color_trc","bt709",
               *audio_options,"-movflags","+faststart",output)
    probe = json.loads(subprocess.check_output([
        "ffprobe","-v","error","-show_streams","-of","json",output]))
    video,audio = probe["streams"]
    shape = (video["codec_name"],video["width"],video["height"],video["avg_frame_rate"],
             int(video["nb_frames"]),audio["codec_name"],audio["channels"])
    if shape != ("h264",1080,1920,"30/1",FRAMES,"aac",2):
        raise ValueError(f"Unexpected export format: {shape}")
    ffmpeg("-xerror","-i",output,"-f","null","-")
    print(f"Verified {FRAMES} frames and stereo AAC. SHA-256 {digest(output)}")


def master(parts, voice, music, output):
    assemble(parts, output, voice=voice, music=music)


def carry_mix(parts, mix_source, output):
    if digest(mix_source) != "193a3f327868a0d1925e1601cc124dc7cb7022334e9149c5f3e3cbf357cfade1":
        raise ValueError("The soundtrack must come from the verified Rev A master.")
    assemble(parts, output, mix_source=mix_source)

    def audio_digest(path):
        return subprocess.check_output(["ffmpeg","-v","error","-i",path,"-map","0:a:0",
                                        "-c","copy","-f","hash","-hash","sha256","-"])
    if audio_digest(output) != audio_digest(mix_source):
        raise ValueError("The exported AAC packets differ from the approved mix.")

    frame_data = subprocess.check_output([
        "ffmpeg","-v","error","-i",output,"-map","0:v:0","-an","-f","framemd5","-"
    ], text=True)
    frames = [line.rsplit(",",1)[1].strip() for line in frame_data.splitlines()
              if line and not line.startswith("#")]
    if len(frames) != FRAMES or any(a==b for a,b in zip(frames,frames[1:])):
        raise ValueError("Rev B requires distinct motion frames throughout the edit.")
    print(f"Verified {len(frames)} distinct consecutive pictures and the exact Rev A AAC payload.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode",required=True)
    part = modes.add_parser("encode")
    for name in ("frames","output"):
        part.add_argument(name,type=Path)
    for name in ("first","last","step"):
        part.add_argument(name,type=int)
    full = modes.add_parser("master")
    for name in ("parts","voice","music","output"):
        full.add_argument(name,type=Path)
    copied = modes.add_parser("carry-mix")
    for name in ("parts","mix_source","output"):
        copied.add_argument(name,type=Path)
    args = vars(parser.parse_args())
    {"encode":encode,"master":master,"carry-mix":carry_mix}[args.pop("mode")](**args)
