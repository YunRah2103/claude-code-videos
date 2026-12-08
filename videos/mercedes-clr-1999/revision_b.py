"""Visual-only Revision B. Preserve every source cut and copy the approved AAC stream."""
import argparse,json,math,subprocess,hashlib
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageEnhance,ImageFilter

W,H=1080,1920
BOLD='/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf'
NARROW='/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf'
REG='/usr/share/fonts/opentype/urw-base35/NimbusSans-Regular.otf'
WHITE=(246,243,233,255);GOLD=(255,193,100,255)
def smooth(v):v=max(0,min(1,v));return v*v*(3-2*v)
def lerp(a,b,t):return a+(b-a)*t
@lru_cache(None)
def font(size,kind=BOLD):return ImageFont.truetype(kind,size)

def cover(im,size,center=(.5,.5),zoom=1):
    w,h=size;ratio=w/h;sw,sh=im.size
    if sw/sh>ratio:ch=sh/zoom;cw=ch*ratio
    else:cw=sw/zoom;ch=cw/ratio
    cx=max(cw/2,min(sw-cw/2,center[0]*sw));cy=max(ch/2,min(sh-ch/2,center[1]*sh))
    return im.resize(size,Image.Resampling.BICUBIC,box=(cx-cw/2,cy-ch/2,cx+cw/2,cy+ch/2))

def grade(im,brightness=1,sat=1):
    if sat!=1:im=ImageEnhance.Color(im).enhance(sat)
    if brightness!=1:im=ImageEnhance.Brightness(im).enhance(brightness)
    return im

def label(text,size=30,color=WHITE):
    f=font(size,REG);box=f.getbbox(text);im=Image.new('RGBA',(max(1,int(f.getlength(text))+8),size+16));ImageDraw.Draw(im).text((3,0),text,font=f,fill=color);return im

@lru_cache(128)
def caption_art(lines,accent,size):
    f=font(size);width=910
    while max(f.getlength(x) for x in lines)>width:size-=1;f=font(size)
    spacing=int(size*1.02);layer=Image.new('RGBA',(1000,spacing*len(lines)+36));d=ImageDraw.Draw(layer)
    for i,line in enumerate(lines):
        d.text((8,6+i*spacing),line,font=f,fill=GOLD if i==accent else WHITE,stroke_width=1,stroke_fill=(16,19,20,110))
    # Small soft shadow helps captions sit over changing original exposures.
    a=layer.getchannel('A');shadow=Image.new('RGBA',layer.size,(0,0,0,0));shadow.putalpha(a.point(lambda v:int(v*.55)).filter(ImageFilter.GaussianBlur(5)))
    out=Image.new('RGBA',(1000,layer.height+10));out.alpha_composite(shadow,(1,5));out.alpha_composite(layer);return out

CUES=[
(0,2.38,['THIS MERCEDES','COULD FLY.'],1,108),
(2.80,4.46,['LE MANS,','1999.'],1,118),
(4.78,6.08,['MARK WEBBER’S','CLR'],1,88),
(6.08,7.49,['WENT AIRBORNE','TWICE.'],1,103),
(7.49,8.34,['BEFORE','THE RACE.'],1,88),
(8.56,10.55,['MERCEDES','STILL STARTED.'],1,94),
(10.95,12.62,['THEN PETER','DUMBRECK'],1,91),
(12.62,14.16,['FLIPPED BEYOND','THE BARRIERS.'],1,88),
(14.95,16.15,['WHEN ITS','NOSE ROSE,'],1,92),
(16.31,17.86,['THE CAR’S','AERODYNAMICS'],1,87),
(17.86,18.92,['COULD GENERATE','LIFT'],1,96),
(18.92,20.05,['INSTEAD OF','DOWNFORCE.'],1,96),
(20.80,22.08,['BOTH DRIVERS','SURVIVED'],1,102),
(22.08,23.58,['ALL THREE','INCIDENTS.'],0,98),
(24.09,25.34,['MERCEDES','WITHDREW'],1,96),
(25.34,26.36,['ITS LAST','CAR.'],1,96),
(26.77,28.50,['THEIR LE MANS','CAMPAIGN WAS OVER.'],1,82)]

class Film:
    def __init__(self,root,scale):
        self.root=root;self.scale=scale;self.size=(round(W*scale),round(H*scale));self.w,self.h=self.size
        self.photos={k:Image.open(root/k).convert('RGB') for k in ['pitlane.jpg','garage.jpg','webber-warmup-02.jpg','webber-warmup-05.jpg']}
        # Static photographic grain, moved with the image: no flickering noise.
        rng=np.random.default_rng(80082);n=rng.integers(0,24,(H,W),dtype=np.uint8);self.grain=Image.fromarray(n).resize(self.size)
        yy=np.linspace(0,1,self.h)[:,None];grad=np.maximum(np.clip((.22-yy)/.22,0,1)*120,np.clip((yy-.53)/.47,0,1)*205);self.shade=Image.new('RGBA',self.size,(3,7,10,0));self.shade.putalpha(Image.fromarray(np.repeat(grad,self.w,axis=1).astype('uint8')))
        self.masks={}
        paper=np.zeros((290,900,4),dtype=np.uint8);noise=rng.integers(-3,4,(290,900),dtype=np.int16)
        for c,b in enumerate([229,223,206]):paper[:,:,c]=np.clip(b+noise,0,255)
        paper[:,:,3]=255;self.press=Image.fromarray(paper,'RGBA');pd=ImageDraw.Draw(self.press)
        pd.text((30,23),'AUTOSPORT ARCHIVE  ·  15 JUNE 1999',font=font(25,REG),fill=(64,60,48,255))
        pd.line((30,67,866,67),fill=(94,87,68,150),width=1)
        pd.text((30,91),'Mercedes denies flaw',font=font(67,NARROW),fill=(25,27,25,255))
        pd.text((30,160),'in race car',font=font(67,NARROW),fill=(25,27,25,255))
        pd.text((32,257),'PERIOD PRESS HEADLINE · RE-TYPESET',font=font(18,REG),fill=(90,81,64,255))
        self.press=self.press.rotate(2,Image.Resampling.BICUBIC,expand=True)
    def pos(self,p):return tuple(round(x*self.scale) for x in p)
    def paste(self,canvas,layer,xy,opacity=1):
        if self.scale!=1:layer=layer.resize((round(layer.width*self.scale),round(layer.height*self.scale)),Image.Resampling.LANCZOS)
        if opacity<1:layer=layer.copy();layer.putalpha(layer.getchannel('A').point(lambda x:round(x*opacity)))
        canvas.alpha_composite(layer,self.pos(xy))
    def background(self,t,photo='pitlane.jpg',light=.36):
        center=(.55+.025*math.sin(t*.17),.5+.015*math.cos(t*.21));im=cover(self.photos[photo],self.size,center,1.15+.015*math.sin(t*.13));return grade(im,light,.25).convert('RGBA')
    def wide(self,frame,t,local,dur,scene):
        canvas=self.background(t,photo='garage.jpg' if scene==6 else 'pitlane.jpg',light=.32)
        # A drifting macro of original film fills the vertical space without a blurred duplicate.
        macro=cover(frame,self.size,(.18,.58),1.8)
        macro=grade(macro,.27,.12).convert('RGBA');canvas=Image.blend(canvas,macro,.35)
        fw=self.w;fh=round(frame.height*fw/frame.width);sharp=frame.resize((fw,fh),Image.Resampling.BICUBIC).convert('RGBA')
        key=(fw,fh)
        if key not in self.masks:
            y=np.arange(fh);edge=max(1,round(75*self.scale));a=np.minimum(np.clip(y/edge,0,1),np.clip((fh-1-y)/edge,0,1));self.masks[key]=Image.fromarray(np.repeat((a*255).astype('uint8')[:,None],fw,axis=1))
        sharp.putalpha(self.masks[key]);shift=lerp(430,365,smooth(local/dur)) if scene==0 else lerp(430,465,smooth(local/dur));canvas.alpha_composite(sharp,(0,round(shift*self.scale)))
        # Sparse metadata integrated with actual imagery, not a separate heading panel.
        if scene==0:
            self.paste(canvas,label('LE MANS  /  1999',32,(220,220,211,230)),(78,150),smooth(local/.22))
        elif scene in [5,6]:self.paste(canvas,label('PETER DUMBRECK  ·  RACE FOOTAGE',27,(230,228,216,220)),(74,220),smooth(local/.18))
        return canvas
    def photo(self,scene,local,dur,t):
        p=local/dur
        if scene==2:
            im=cover(self.photos['webber-warmup-02.jpg'],self.size,(.5,.43),lerp(1,1.10,smooth(p))).convert('RGBA')
            self.paste(im,label('MARK WEBBER  /  SATURDAY WARM-UP',27), (70,155),smooth(local/.25))
            self.paste(im,label('Frédéric Le Floc’h · ACO 1999',24,(220,220,211,230)),(74,1610))
            return im
        if scene==3:
            # One physical archive-photo composition, opening into a close-up of the same event.
            bg=self.background(t,photo='webber-warmup-02.jpg',light=.48)
            photo=self.photos['webber-warmup-05.jpg'];width=round(1040*lerp(.94,1.12,smooth(p)));height=round(photo.height*width/photo.width)
            card=Image.new('RGBA',(width+28,height+62),(226,220,203,255));card.paste(photo.resize((width,height),Image.Resampling.BICUBIC),(14,14));ImageDraw.Draw(card).text((28,height+24),'SATURDAY WARM-UP · THE SECOND INCIDENT',font=font(20,REG),fill=(45,44,39,255));card=card.rotate(lerp(-4,-1,p),Image.Resampling.BICUBIC,expand=True)
            self.paste(bg,card,((1080-card.width)/2,lerp(390,325,smooth(p))))
            self.paste(bg,label('ARCHIVE PHOTOGRAPHS',28,(230,223,204,220)),(78,190))
            return bg
        im=cover(self.photos['pitlane.jpg'],self.size,(lerp(.52,.61,smooth(p)),.53),lerp(1.03,1.08,p));return grade(im,.91,.88).convert('RGBA')
    def racing(self,frame,scene,local,dur,t):
        # Follow the white CLR across the corner; track coordinates are from the source scout.
        absolute=(8.9 if scene==1 else 9.2)+local
        keys=[(8.9,.30),(9.4,.16),(9.9,.22),(10.4,.32),(10.9,.40),(11.4,.52),(11.9,.68),(12.55,.88)]
        cx=float(np.interp(absolute,[k[0] for k in keys],[k[1] for k in keys]));cy=.50
        canvas=cover(frame,self.size,(cx,cy),1).convert('RGBA')
        if scene==1:self.paste(canvas,label('24 HEURES DU MANS',29), (75,160),smooth(local/.2))
        return canvas
    def crew(self,frame,scene,local,dur):
        # Slow camera drift follows the mechanics and the foreground face, never a fixed box.
        cx={9:(.54,.62),10:(.58,.67),11:(.64,.70)}[scene];im=cover(frame,self.size,(lerp(*cx,smooth(local/dur)),.51),1+.025*smooth(local/dur));return grade(im,.90,.83).convert('RGBA')
    def diagram(self,canvas,t):
        elapsed=t-14.85;amount=smooth(elapsed/2.3);angle=math.radians(8*amount);a=Image.new('RGBA',(W,H));d=ImageDraw.Draw(a)
        # Original qualitative silhouette, not a model or an accident simulation.
        # Nose is left; the car pitches about its rear contact patch.
        ox,oy=130,1115;scale=.98;pivot=(830,1260)
        body=[(0,108),(50,80),(220,66),(320,28),(435,27),(505,65),(650,78),(735,78),(747,101),(722,123),(5,124)]
        def tr(pt):
            x=ox+pt[0]*scale;y=oy+pt[1]*scale;dx=x-pivot[0];dy=y-pivot[1];return (pivot[0]+dx*math.cos(angle)-dy*math.sin(angle),pivot[1]+dx*math.sin(angle)+dy*math.cos(angle))
        for yy in [1080,1190,1300]:d.line((72,yy,1000,yy),fill=(215,224,222,22),width=1)
        # Moving airflow paths, increasingly diverted under the lifted floor.
        for row in range(4):
            pts=[]
            for x in range(55,1025,5):
                y=1240+row*24-amount*60*math.exp(-((x-310)/300)**2);pts.append((x,y))
            d.line(pts,fill=(255,190,95,75+row*13),width=3)
            pos=(elapsed*235+row*230)%970+55;yy=1240+row*24-amount*60*math.exp(-((pos-310)/300)**2);d.line((pos-32,yy,pos+4,yy),fill=GOLD,width=5)
        d.polygon([tr(p) for p in body],fill=(15,25,30,230),outline=(237,237,226,245),width=4)
        for center in [(142,121),(610,121)]:
            xx,yy=tr(center);d.ellipse((xx-33,yy-33,xx+33,yy+33),fill=(10,17,20,255),outline=(211,217,210,240),width=4);d.ellipse((xx-12,yy-12,xx+12,yy+12),outline=(211,217,210,190),width=3)
        d.line((70,1335,1008,1335),fill=(201,214,212,145),width=3)
        if elapsed>.45:
            alpha=round(255*smooth((elapsed-.45)/.5));x=595;y=1100-45*amount;d.line((x,1220,x,y),fill=(*GOLD[:3],alpha),width=7);d.polygon([(x,y-16),(x-17,y+15),(x+17,y+15)],fill=(*GOLD[:3],alpha));d.text((x+30,y+26),'LIFT',font=font(35),fill=(*GOLD[:3],alpha))
        d.text((76,1380),'ILLUSTRATIVE AIRFLOW · NOT TO SCALE',font=font(23,REG),fill=(214,221,214,210))
        self.paste(canvas,a,(0,0))
    def render(self,frame,scene,local,dur,t):
        if scene in [0,5,6]:im=self.wide(frame,t,local,dur,scene)
        elif scene in [2,3,4]:im=self.photo(scene,local,dur,t)
        elif scene in [1,8]:im=self.racing(frame,scene,local,dur,t)
        elif scene==7:
            # The original freeze continues to anchor the explanation; motion comes from the diagram.
            im=cover(frame,self.size,(.72,.44),1.05+.035*smooth(local/dur));im=grade(im,.44,.35).convert('RGBA')
        else:im=self.crew(frame,scene,local,dur)
        # Bottom/top falloff stays over real imagery, removing all empty header/footer boxes.
        im.alpha_composite(self.shade)
        if scene in [7,8]:
            # Space is reserved for the aerodynamic diagram, with captions above it.
            self.diagram(im,t)
        if 24.20<t<26.35:
            amount=smooth((t-24.20)/.25)*smooth((26.35-t)/.18)
            self.paste(im,self.press,(65,165+22*(1-amount)),amount*.97)
        for st,en,lines,accent,size in CUES:
            if st<=t<en:
                art=caption_art(tuple(lines),accent,size);entry=smooth((t-st)/.17);exit=min(1,(en-t)/.09)
                y=1430 if scene not in [7,8] else 675
                if scene==0:y=1350
                if scene==4:y=420
                # Each phrase settles into the footage, with selective size/colour emphasis.
                self.paste(im,art,(68,y+26*(1-entry)),entry*exit)
                break
        if scene==4:self.paste(im,label('PRACTICE PHOTOGRAPH · MARTIN LEE / CC BY-SA 2.0',22,(210,210,200,210)),(75,1635))
        return im.convert('RGB')

def read_frames(path,start,duration):
    if path.suffix.lower() not in ['.mp4','.mov','.mkv']:
        return [Image.open(path).convert('RGB')]
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','json',str(path)]));sw=meta['streams'][0]['width'];sh=meta['streams'][0]['height']
    cmd=['ffmpeg','-v','error','-threads','2','-ss',str(start),'-i',str(path),'-t',str(duration),'-vf','fps=25','-an','-pix_fmt','rgb24','-f','rawvideo','-']
    raw=subprocess.check_output(cmd);stride=sw*sh*3;return [Image.frombytes('RGB',(sw,sh),raw[i:i+stride]) for i in range(0,len(raw)-stride+1,stride)]

def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--preview',action='store_true');p.add_argument('--stills',action='store_true');args=p.parse_args();root=args.root.resolve();out=root/'revision-b';out.mkdir(exist_ok=True)
    plan=json.loads((Path(__file__).parent/'edit-plan.json').read_text());scale=.5 if args.preview else 1;fps=60;film=Film(root,scale);pictures=out/('picture-preview.mp4' if args.preview else 'picture.mp4')
    if not args.stills:
        log=(out/'encode.log').open('w');encoder=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{film.w}x{film.h}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-threads','4','-pix_fmt','yuv420p','-video_track_timescale','60000',str(pictures)],stdin=subprocess.PIPE,stderr=log)
    previous=None;total=0
    for idx,s in enumerate(plan):
        duration=s['end']-s['start'];frames=read_frames(root/s['file'],s.get('source_start',0),duration);count=round(duration*fps)
        indices=range(count) if not args.stills else [min(count-1,round(min(duration*.5,.7)*fps))]
        for n in indices:
            local=n/fps;t=s['start']+local;frame=frames[min(len(frames)-1,int(local*25))];im=film.render(frame,idx,local,duration,t)
            # Brief photographic dissolves preserve the approved timeline and source order.
            if previous is not None and idx in [2,3,4,7,8,9] and n<8:im=Image.blend(previous,im,smooth((n+1)/8))
            if not args.stills:encoder.stdin.write(im.tobytes());total+=1
            if n in [min(count-1,round(.7*fps)),count-1]:im.save(out/f'scene-{idx:02d}-{n:03d}.jpg',quality=93)
            if args.stills:im.save(out/f'look-{idx:02d}.jpg',quality=93)
            last=im
        previous=last
        print(f'Scene {idx+1}/{len(plan)}: original source and timing preserved',flush=True)
    if args.stills:return
    encoder.stdin.close();code=encoder.wait();log.close()
    if code:raise RuntimeError((out/'encode.log').read_text()[-3000:])
    final=out/('Revision_B_preview.mp4' if args.preview else 'YUB_008_Mercedes_CLR_Revision_B.mp4')
    original=root/'YUB_008_Mercedes_CLR_The_Car_That_Flew.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(pictures),'-i',str(original),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','copy','-t','28.7','-movflags','+faststart',str(final)],check=True)
    print('Exported',final,'frames',total,flush=True)
if __name__=='__main__':main()
