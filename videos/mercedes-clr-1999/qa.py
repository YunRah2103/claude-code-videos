"""Technical checks for the real exported master; does not claim auditory review."""
import hashlib,json,subprocess,sys
from pathlib import Path
from fractions import Fraction
p=Path(sys.argv[1]);meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]));v=next(s for s in meta['streams'] if s['codec_type']=='video');a=next(s for s in meta['streams'] if s['codec_type']=='audio')
assert (v['width'],v['height'],Fraction(v['avg_frame_rate']),v['codec_name'],v['pix_fmt'])==(1080,1920,60,'h264','yuv420p')
assert 25<=float(meta['format']['duration'])<=30
assert a['codec_name']=='aac' and int(a['sample_rate'])==48000
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(p),'-f','null','-'],check=True)
report={'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'duration':float(meta['format']['duration']),'width':v['width'],'height':v['height'],'fps':str(Fraction(v['avg_frame_rate'])),'codec':'h264','audio':'aac 48 kHz stereo','full_decode':'PASS','listening_review':'NOT PERFORMED: no reliable listening capability in this session','publication':'PRIVATE PROTOTYPE; approval and footage rights verification required'}
p.with_suffix('.qa.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
