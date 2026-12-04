"""Verify the exact delivered master without substituting container frame-rate metadata for motion."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


def output(*args):
    return subprocess.check_output([str(a) for a in args],stderr=subprocess.STDOUT).decode()


def verify(path,report):
    data=json.loads(output('ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',path))
    video=next(s for s in data['streams'] if s['codec_type']=='video')
    audio=next(s for s in data['streams'] if s['codec_type']=='audio')
    assert (video['width'],video['height'])==(1080,1920)
    assert video['codec_name']=='h264'
    assert video['avg_frame_rate']=='30/1'
    assert int(video['nb_read_frames'])==540
    assert 17.99<=float(data['format']['duration'])<=18.05
    hashes=output('ffmpeg','-v','error','-i',path,'-map','0:v:0','-f','framemd5','-').splitlines()
    hashes=[line.rsplit(',',1)[-1].strip() for line in hashes if line and not line.startswith('#')]
    duplicates=sum(a==b for a,b in zip(hashes,hashes[1:]))
    assert len(hashes)==540 and duplicates==0
    output('ffmpeg','-v','error','-i',path,'-f','null','-')
    levels=output('ffmpeg','-hide_banner','-i',path,'-af','loudnorm=I=-14:TP=-1:LRA=8:print_format=json','-f','null','-')
    block=json.loads(levels[levels.rfind('{'):levels.rfind('}')+1])
    print(f"{path.name}: {block['input_i']} LUFS, {block['input_tp']} dBTP", flush=True)
    assert float(block['input_tp'])<=-1.0
    assert -15.5 <= float(block["input_i"]) <= -12.5
    result={
        'filename':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'width':video['width'],'height':video['height'],'codec':video['codec_name'],
        'fps':30,'decoded_frames':len(hashes),'consecutive_identical_decoded_frames':duplicates,
        'duration':float(data['format']['duration']),'audio_codec':audio['codec_name'],
        'audio_integrated_lufs':float(block['input_i']),'audio_true_peak_dbtp':float(block['input_tp']),
        'full_decode':'passed',
        'scope':'Numerical file checks. Visual and listening review must be recorded separately.',
    }
    report.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('video',type=Path)
    p.add_argument('report',type=Path)
    a=p.parse_args()
    verify(a.video,a.report)
