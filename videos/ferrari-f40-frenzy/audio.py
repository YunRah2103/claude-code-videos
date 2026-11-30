"""Use Gemini's real continuous take, aligning to the story when possible."""
from pathlib import Path
import subprocess,sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.yub_narration import placed_recording,read_manifest
raw,output=map(Path,sys.argv[1:])
spec=read_manifest(Path(__file__).with_name("narration.json"))
try:
    placed_recording(raw,spec,24.0,output)
except ValueError as error:
    # A dictionary mismatch must never replace the real Orus take with another voice.
    print("Alignment fallback to continuous original Orus:",error)
    d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(raw)]))
    tempo=max(1,d/23.6)
    if tempo>1.22:
        raise ValueError(f"Orus take too long for natural 24s delivery: {d:.2f}s")
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(raw),"-af",f"silenceremove=start_periods=1:start_duration=0.02:start_threshold=-48dB,atempo={tempo},apad","-t","24","-ar","24000","-ac","1",str(output)],check=True)
