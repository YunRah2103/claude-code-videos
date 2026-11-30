"""Conform the single Orus take and extract the phones that drive the presenter."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np
from pocketsphinx import Decoder

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.yub_narration import RATE, decoded, read_manifest, write_pcm
from tools.yub_presenter_speech import CLOSED, SHAPES
from reva_timeline import FPS, FRAMES

SCRIPT = Path(__file__).with_name("reva-narration.json")
TEMPO = .96


def recognize_phones(recording, lines):
    groups = [re.findall(r"[a-z]+(?:'[a-z]+)*", line.get("alignment", line["text"]).lower())
              for line in lines]
    expected = [word for group in groups for word in group]
    audio = decoded(recording, 16000)
    decoder = Decoder(samprate=16000, bestpath=False)
    decoder.set_align_text(" ".join(expected))

    def decode():
        decoder.start_utt()
        decoder.process_raw(audio, full_utt=True)
        decoder.end_utt()

    decode()
    decoder.set_alignment()
    decode()
    alignment = decoder.get_alignment()
    entries = []
    for word in alignment:
        phones = [(phone.name, phone.start/100, (phone.start+phone.duration)/100)
                  for phone in word]
        entries.append((re.sub(r"\(\d+\)$", "", word.name), phones))
    spoken = [word for word, _ in entries if not word.startswith("<")]
    if spoken != expected:
        raise ValueError(f"Orus alignment differs from the script: {spoken}")
    return groups, entries


def conformed(raw, out):
    lines = read_manifest(SCRIPT)["lines"]
    groups, entries = recognize_phones(raw, lines)
    audio = np.frombuffer(decoded(raw, RATE), dtype="<i2")
    cue_end = np.cumsum([len(group) for group in groups])
    cursor = 0
    pieces = []
    words = []
    lines_end = []
    index = 0
    for word, phones in entries:
        start, end = phones[0][1], phones[-1][2]
        if word.startswith("<"):
            # Retain short inner pauses and limit sentence gaps in the continuous take.
            duration = min(end-start, .17 if index in cue_end else .13)
            sample_count = round(duration*RATE)
            if sample_count:
                start_sample = round(start*RATE)
                stop_sample = round(end*RATE)
                lead = sample_count//2
                pieces.extend((audio[start_sample:start_sample+lead],
                               audio[stop_sample-(sample_count-lead):stop_sample]))
                cursor += sample_count
            continue
        base = cursor/RATE
        clip = audio[round(start*RATE):round(end*RATE)]
        pieces.append(clip)
        cursor += len(clip)
        words.append((word, [(phone, base + a-start, base + b-start) for phone,a,b in phones]))
        index += 1
        if index in cue_end:
            lines_end.append(base + end-start)

    source = np.concatenate(pieces).astype("<i2").tobytes()
    # Slow the single take slightly after tightening the silent gaps. The same transform
    # applies to each phoneme timestamp so the original delivery drives the facial motion.
    paced = subprocess.check_output([
        "ffmpeg", "-v", "error", "-f", "s16le", "-ac", "1", "-ar", str(RATE), "-i", "-",
        "-af", f"atempo={TEMPO}", "-f", "s16le", "-"], input=source)
    duration = FRAMES/FPS
    padded_bytes = round(duration*RATE)*2
    if len(paced) > padded_bytes:
        raise ValueError("The natural Orus take is longer than the picture.")
    write_pcm(out/"voice.wav", paced.ljust(padded_bytes, b"\0"))
    alignment = [(phone,start/TEMPO,end/TEMPO) for _,phones in words for phone,start,end in phones]
    phonemes = [phone for phone in alignment if phone[2] > phone[1]]
    times = (np.arange(FRAMES)+.5)/FPS
    centres = np.array([(start+end)/2 for _,start,end in phonemes])
    positions = np.searchsorted(centres, times)
    left = np.clip(positions-1, 0, len(centres)-1)
    right = np.clip(positions, 0, len(centres)-1)
    shapes = np.array([SHAPES.get(phone, (.25, .97, .04)) for phone,_,_ in phonemes])
    blend = np.clip((times-centres[left])/np.maximum(.001, centres[right]-centres[left]), 0, 1)
    mouth = shapes[left]*(1-blend[:,None]) + shapes[right]*blend[:,None]
    active = np.array([any(start-.014<=time<=end+.014 for _,start,end in phonemes)
                       for time in times])
    mouth[~active] = CLOSED
    pcm = np.frombuffer(paced, dtype="<i2").astype(float) / 32768
    envelope = np.array([np.sqrt(np.mean(chunk**2)) if len(chunk) else 0
                         for chunk in np.array_split(pcm, max(1, round(len(pcm)/RATE*FPS)))])
    envelope = np.pad(envelope, (0,max(0,FRAMES-len(envelope))))[:FRAMES]
    stress = np.clip(envelope * 5,0,1)
    out.joinpath("speech.json").write_text(json.dumps({
        "samples": np.column_stack((mouth, stress)).round(5).tolist(),
        "lines_end": [round(end/TEMPO,3) for end in lines_end],
        "words": [(word, round(phones[0][1]/TEMPO,3), round(phones[-1][2]/TEMPO,3))
                  for word,phones in words],
    }))
    print("Line ends in seconds:", [round(end/TEMPO, 2) for end in lines_end])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    conformed(args.raw, args.out)
