import json,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(sys.argv[1]);dest=root/'scout';dest.mkdir(exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
for src in sorted((root/'sources').glob('*.mp4')):
 meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(src)]));(dest/(src.stem+'.json')).write_text(json.dumps(meta,indent=2))
 duration=float(meta['format']['duration']);folder=dest/src.stem;folder.mkdir(exist_ok=True)
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-vf','fps=1/2,scale=320:-2','-q:v','3',str(folder/'%03d.jpg')],check=True)
 frames=sorted(folder.glob('*.jpg'));cols=4;rows=(len(frames)+cols-1)//cols;sheet=Image.new('RGB',(cols*340,rows*275),(13,16,18));draw=ImageDraw.Draw(sheet)
 for i,p in enumerate(frames):
  im=Image.open(p);im.thumbnail((320,240));x=(i%cols)*340+10;y=(i//cols)*275;sheet.paste(im,(x,y));draw.text((x,y+243),f'{src.stem} / {i*2:02d}s',font=font,fill='white')
 sheet.save(dest/(src.stem+'-sheet.jpg'),quality=90)
 print(src.name,duration,[(s.get('width'),s.get('height'),s.get('avg_frame_rate')) for s in meta['streams'] if s['codec_type']=='video'])
