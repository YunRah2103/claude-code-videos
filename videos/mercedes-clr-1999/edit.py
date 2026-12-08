"""One archival CLR edit; FFmpeg only. No publishing or voice synthesis."""
import argparse,json,math,subprocess,wave
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

W,H,FPS=1080,1920,60
FONT='/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf'
REG='/usr/share/fonts/opentype/urw-base35/NimbusSans-Regular.otf'
WHITE=(244,242,235,255); AMBER=(247,185,100,255)

def run(cmd):
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)

def fit_text(draw,text,x,y,size,color,maxwidth=900,font=FONT):
    f=ImageFont.truetype(font,size)
    while draw.textlength(text,font=f)>maxwidth:
        size-=1;f=ImageFont.truetype(font,size)
    draw.text((x,y),text,font=f,fill=color,stroke_width=0)

def overlay(root,scene,index):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    # Fine rule and quiet archive label, deliberately no logo/UI decoration.
    d.line((84,119,965,119),fill=(142,151,153,110),width=1)
    fit_text(d,scene.get('label','LE MANS / 1999'),84,70,29,(184,193,194,255),font=REG)
    for i,line in enumerate(scene.get('title',[])):
        fit_text(d,line,80,170+i*101,scene.get('title_size',91),AMBER if i==scene.get('accent',-1) else WHITE)
    if scene.get('credit'):
        fit_text(d,scene['credit'],84,1280,22,(151,161,165,255),font=REG)
    if scene.get('aero'):
        # Qualitative annotation; no claim to CFD or a measured accident reconstruction.
        fit_text(d,'ILLUSTRATIVE / NOSE-UP PITCH',84,1270,24,(179,189,193,255),font=REG)
        d.line((795,1050,795,895),fill=AMBER,width=7)
        d.polygon([(795,872),(774,911),(816,911)],fill=AMBER)
        fit_text(d,'LIFT',750,1070,31,AMBER,font=FONT)
    path=root/'edit'/f'overlay-{index:02d}.png';im.save(path);return path

def ass_time(t):
    cent=round(t*100);return f'{cent//360000}:{cent//6000%60:02d}:{cent//100%60:02d}.{cent%100:02d}'

def captions(root):
    # Timings derive from forced alignment of the original, unaccelerated 02 take.
    groups=[(2.80,4.46,'Le Mans, 1999.'),(4.78,6.08,"Mark Webber’s CLR"),(6.08,7.49,'went airborne TWICE'),(7.49,8.34,'before the race.'),(8.56,10.55,'Mercedes still started.'),(10.95,12.62,'Then Peter Dumbreck'),(12.62,14.16,'flipped beyond the barriers.'),(14.95,16.15,'When its nose rose,'),(16.31,17.86,"the car’s aerodynamics"),(17.86,18.92,'could generate lift'),(18.92,20.05,'instead of downforce.'),(20.80,22.08,'Both drivers survived'),(22.08,23.58,'all three incidents.'),(24.09,25.34,'Mercedes withdrew'),(25.34,26.36,'its last car.'),(26.77,28.36,'Their Le Mans campaign was over.')]
    header='''[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Nimbus Sans,57,&H00F4F2ED,&H00F4F2ED,&H0012100D,&H00000000,-1,0,0,0,100,100,0,0,1,1,0,5,100,175,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'''
    lines=[]
    for st,en,text in groups:
        if len(text)>34:text=text.replace(' campaign','\\Ncampaign')
        lines.append(f'Dialogue: 0,{ass_time(st)},{ass_time(en)},Default,,0,0,0,,{{\\pos(505,1440)\\fad(45,45)}}'+text)
    path=root/'edit'/'captions.ass';path.write_text(header+'\n'.join(lines)+'\n');return path

def main():
    a=argparse.ArgumentParser();a.add_argument('root',type=Path);a.add_argument('--plan',type=Path,required=True);a.add_argument('--preview',action='store_true');args=a.parse_args();root=args.root.resolve();(root/'edit').mkdir(exist_ok=True)
    scenes=json.loads(args.plan.read_text());outputs=[]; audio=[]
    for i,s in enumerate(scenes):
        duration=round((s['end']-s['start'])*FPS)/FPS;src=root/s['file'];op=overlay(root,s,i);out=root/'edit'/f'shot-{i:02d}.mp4'
        fps=30 if args.preview else 60;oh=960 if args.preview else H;ow=540 if args.preview else W
        cmd=['ffmpeg','-v','error','-y','-threads','2']
        if s.get('still'):cmd+=['-loop','1','-framerate',str(fps),'-i',str(src)]
        else:cmd+=['-ss',str(s.get('source_start',0)),'-i',str(src)]
        cmd+=['-loop','1','-framerate',str(fps),'-i',str(op)]
        # Fit the full archive frame in the picture window. No optical interpolation.
        base="fps=%d,scale=1080:810:force_original_aspect_ratio=decrease:flags=bicubic,pad=1080:810:(ow-iw)/2:(oh-ih)/2:color=0x0b1013,setsar=1"%fps
        if s.get('still'):base+=f",zoompan=z='min(1.04,1+on*0.00004)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x810:fps={fps}"
        base+=",pad=1080:1920:0:430:color=0x0b1013"
        vf=f'[0:v]{base}[base];[base][1:v]overlay=0:0:shortest=1'
        if args.preview:vf+=',scale=540:960'
        vf+='[v]'
        cmd+=['-filter_complex',vf,'-map','[v]','-t',str(duration),'-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-r',str(fps),'-video_track_timescale','60000',str(out)]
        try:run(cmd)
        except subprocess.CalledProcessError as e:raise RuntimeError(e.stderr.decode()[-2200:]) from e
        outputs.append(out)
        # Archival sound always comes from the matching genuine source, never a synthetic engine.
        ap=root/'edit'/f'source-audio-{i:02d}.wav'
        if not s.get('still'):
            ac=['ffmpeg','-v','error','-y','-ss',str(s.get('source_start',0)),'-i',str(src),'-t',str(duration),'-vn','-af','highpass=f=90,lowpass=f=4000,afade=t=in:d=0.025,afade=t=out:st=%.3f:d=0.025'%(max(0,duration-.025)),'-ar','48000','-ac','2',str(ap)]
            run(ac)
        else:
            run(['ffmpeg','-v','error','-y','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',str(duration),str(ap)])
        audio.append(ap); print('Rendered shot',i,flush=True)
    def concat(paths,name):
        f=root/'edit'/f'{name}.txt';f.write_text('\n'.join("file '"+str(p)+"'" for p in paths));return f
    pic=root/'edit'/'picture.mp4';arch=root/'edit'/'archive.wav'
    run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(concat(outputs,'picture')),'-c','copy',str(pic)])
    run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(concat(audio,'archive')),'-c:a','pcm_s16le',str(arch)])
    sub=captions(root);final=root/('CLR_preview.mp4' if args.preview else 'YUB_008_Mercedes_CLR_The_Car_That_Flew.mp4');voice=root/'voice'/'02-eyewitness.wav';score=root/'original-tension-score.wav'
    mix="[1:a]highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=7,apad,asplit=3[vo][sc1][sc2];[2:a]volume=0.32[mus];[mus][sc1]sidechaincompress=threshold=0.025:ratio=5:attack=30:release=350[m];[3:a]volume=0.11[ar];[ar][sc2]sidechaincompress=threshold=0.02:ratio=8:attack=8:release=230[a];[vo][m][a]amix=inputs=3:duration=first:normalize=0,volume=1.4dB,afade=t=out:st=28.35:d=0.35,alimiter=limit=0.891:level=false[aout]"
    run(['ffmpeg','-v','error','-y','-i',str(pic),'-i',str(voice),'-i',str(score),'-i',str(arch),'-filter_complex',mix,'-map','0:v','-map','[aout]','-vf',f"ass={sub}",'-t',str(scenes[-1]['end']),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart',str(final)])
    print(final)
if __name__=='__main__':main()
