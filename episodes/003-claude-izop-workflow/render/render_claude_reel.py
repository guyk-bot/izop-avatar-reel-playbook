from pathlib import Path
from functools import lru_cache
import bisect
import json
import math
import re
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / 'video'
SOURCE = VIDEO / 'HappyWan - Complete Avatar Preview (Updated CTA).mp4'
FF = imageio_ffmpeg.get_ffmpeg_exe()
LIBRARY=ROOT/'audio'/'library'
FONT_DIR = ROOT / 'render' / 'fonts' / 'lato'
LATO = FONT_DIR / 'Lato-Black.ttf'
BODONI = Path('C:/Windows/Fonts/BOD_BI.TTF')
W, H, FPS = 720, 1280, 24
transcript = json.loads(SOURCE.with_suffix('.transcript.json').read_text(encoding='utf8'))
words = [w for s in transcript['segments'] for w in s['words']]
script_words = transcript['expected'].split()
assert len(words) == len(script_words) == 89

# Timed phrase groups keep the captions short and readable.
groups = [
 (0,1), (2,3), (4,6), (7,9), (10,12), (13,15), (16,17), (18,20),
 (21,23), (24,26), (27,28), (29,31), (32,34), (35,36), (37,41),
 (42,45), (46,49), (50,51), (52,55), (56,58), (59,60), (61,64),
 (65,67), (68,70), (71,72), (73,75), (76,80), (81,82), (83,85), (86,88)
]
caption_starts = [max(0, words[a]['start']-.035) for a,b in groups]
accent_words = {'claude','annihilated','instagram','entire','workflow','engagement','analytics','set','plugins','izop','connector','free','analyze','performance','plan','scripts','generate','videos','edit','comments','messages','schedule','socials','ai','guide','link'}
brands = {'claude','izop','ai','instagram'}

def clean(word):
    return re.sub(r'[^a-z0-9]', '', word.lower())

def ease(t):
    t = float(np.clip(t, 0, 1))
    return t*t*(3-2*t)

@lru_cache(maxsize=120)
def font(path, size):
    return ImageFont.truetype(str(path), size)

@lru_cache(maxsize=80)
def caption_art(group_index):
    a,b = groups[group_index]
    text = script_words[a:b+1]
    if a == 81:text = ['COMMENT','iZop']
    accent = [i for i,w in enumerate(text) if clean(w) in accent_words]
    accent = accent[-1] if accent else -1
    size = 54 if len(text)<=3 else 46
    if a == 81: size = 68
    specs = [(w, font(BODONI if j==accent else LATO, size + (8 if j==accent else 0)), j==accent) for j,w in enumerate(text)]
    d = ImageDraw.Draw(Image.new('L',(1,1)))
    while sum(d.textlength(w,font=f) for w,f,is_accent in specs)+12*(len(specs)-1)>568:
        size -= 2
        specs = [(w,font(BODONI if j==accent else LATO,size+(8 if j==accent else 0)),j==accent) for j,w in enumerate(text)]
    widths = [d.textlength(w,font=f) for w,f,_ in specs]
    total = sum(widths)+12*(len(widths)-1)
    layer = Image.new('RGBA',(W,122)); ld = ImageDraw.Draw(layer)
    x = (W-total)/2
    for (w,f,is_accent), width in zip(specs,widths):
        fill = (222,204,255,255) if is_accent and clean(w) in brands else ((255,208,151,255) if is_accent else (255,249,236,255))
        ld.text((x+1,84), w, font=f, anchor='ls', fill=(14,10,17,225), stroke_width=4, stroke_fill=(11,8,15,225))
        ld.text((x,80), w, font=f, anchor='ls', fill=fill, stroke_width=1,stroke_fill=(20,15,24,245))
        x += width+12
    return np.asarray(layer)

def alpha_overlay(frame, src, x, y, opacity=1):
    x,y = round(x),round(y)
    x0,y0 = max(0,x),max(0,y)
    x1,y1 = min(W,x+src.shape[1]),min(H,y+src.shape[0])
    if x0>=x1 or y0>=y1:return
    patch = src[y0-y:y1-y,x0-x:x1-x]
    alpha = patch[:,:,3:4].astype(np.float32)*opacity/255
    region = frame[y0:y1,x0:x1]
    region[:] = np.round(region*(1-alpha)+patch[:,:,:3][:,:,::-1]*alpha).astype(np.uint8)

@lru_cache(maxsize=12)
def cursor_sprite(height=32):
    scale = 4
    pts = np.float32([[2,1],[2,23],[8,17],[13,28],[17,26],[12,15],[22,15]])
    pts = [(round(x*height*scale/29+3*scale),round(y*height*scale/29+3*scale)) for x,y in pts]
    im = Image.new('RGBA',(int(height*scale*.95)+36*scale//4,height*scale+10*scale))
    d = ImageDraw.Draw(im)
    shade = [(x+scale,y+scale) for x,y in pts]
    d.polygon(shade,fill=(0,0,0,100))
    d.polygon(pts, fill=(9,9,10,255))
    d.line(pts+[pts[0]],fill=(255,255,255,255),width=round(1.35*scale),joint='curve')
    im=im.resize((im.width//scale,im.height//scale),Image.Resampling.LANCZOS)
    return np.array(im), (round(pts[0][0]/scale),round(pts[0][1]/scale))

def curve(start,end,u,bend):
    u=ease(u)
    a,b=np.array(start,dtype=float),np.array(end,dtype=float)
    c=a+(b-a)*.3+np.array(bend)
    d=a+(b-a)*.72+np.array(bend)*.55
    return (1-u)**3*a+3*(1-u)**2*u*c+3*(1-u)*u*u*d+u**3*b

def draw_pointer(frame, pos):
    sprite,hot=cursor_sprite()
    alpha_overlay(frame,sprite,pos[0]-hot[0],pos[1]-hot[1])

# Source crops focus on genuine controls, avoiding other personal accounts,
# private inbox rows, unrelated plugin listings and the calendar warning.
def load_crop(folder,name,rect=None):
    im=Image.open(ROOT/folder/name).convert('RGB')
    if rect:im=im.crop(rect)
    return im

screens = {
 'plugin':load_crop('references/claude-captures','01-plugin-search.png',(302,22,1143,516)),
 'connector':load_crop('references/claude-captures','02-add-custom-connector.png'),
 'connected':load_crop('references/claude-captures','03-connector-connected.png',(299,44,1535,406)),
 'prompt':load_crop('references/claude-captures','04-real-claude-prompt.png'),
 'studio':load_crop('references/rejected-izop-captures','studio.png',(29,103,540,755)),
 'inbox':load_crop('references/rejected-izop-captures','inbox.png',(177,120,663,616)),
 'analytics':load_crop('references/rejected-izop-captures','analytics.png',(401,541,1784,938)),
 'calendar':load_crop('references/rejected-izop-captures','calendar-month.png',(383,374,1235,1076)),
 'editor':load_crop('references/rejected-izop-captures','editor.png',(366,246,1434,924)),
 'composer':load_crop('references/rejected-izop-captures','composer.png',(24,107,997,663)),
}
# Crop the real app's header independently so it stays crisp on mobile.
headers={}
for name in ('studio','inbox','analytics','calendar','editor','composer'):
    file='calendar-month.png' if name=='calendar' else name+'.png'
    rect=(20,3,1030,73) if name=='analytics' else (105,3,1100,73)
    headers[name]=load_crop('references/rejected-izop-captures',file,rect)
# A dark studio-colored backdrop keeps the real interface legible.
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
glow_violet=np.exp(-(((xx-610)/450)**2+((yy-410)/640)**2))
glow_blue=np.exp(-(((xx-80)/430)**2+((yy-800)/650)**2))
ui_background=(np.array([23,18,16],np.float32)+glow_violet[:,:,None]*np.array([39,10,26],np.float32)+glow_blue[:,:,None]*np.array([25,12,1],np.float32)).clip(0,255).astype(np.uint8)
def prompt_state(im,u):
    # Reveal the existing captured text in its original positions.
    # Rectangular erasure uses the exact composer background color.
    shown=im.copy()
    d=ImageDraw.Draw(shown)
    source=im.copy()
    d.rectangle((8,13,812,66),fill=im.getpixel((11,15)))
    first_end=793
    split=.78
    if u<=split:
        right=round(12+(first_end-12)*u/split)
        if right>12:shown.paste(source.crop((12,13,right,40)),(12,13))
    else:
        shown.paste(source.crop((12,13,812,40)),(12,13))
        right=round(12+142*(u-split)/(1-split))
        shown.paste(source.crop((12,40,right,66)),(12,40))
    return shown

def plugin_state(im,u):
    if u>=.55:return im
    out=im.copy()
    rgb=im.getpixel((103,101))
    d=ImageDraw.Draw(out)
    # Reveal the actual typed search text rather than inventing new UI.
    left=62
    right=min(108,round(left+47*max(0,u/.55)))
    d.rectangle((right,92,108,117),fill=rgb)
    return out

# Each cutaway uses a real screenshot and moves in the same direction as
# the cursor rather than jumping between fixed zoom levels.
shots = [
 (3.65,5.82,'studio'),(5.82,7.45,'inbox'),(7.46,9.38,'analytics'),
 (11.78,13.47,'plugin'),(13.47,15.32,'connector'),(15.32,16.81,'connected'),
 (16.81,19.66,'prompt'),(19.66,21.79,'calendar'),
 (23.12,25.14,'studio'),(25.14,26.52,'editor'),
 (26.52,28.93,'inbox'),(28.93,33.00,'composer')
]
shot_starts=[s[0] for s in shots]

def overlay_screen(frame,t,shot):
    a,b,kind=shot
    elapsed=t-a; span=b-a; u=max(0,min(1,elapsed/span))
    # A quiet charcoal backdrop, derived from the live talking shot colors.
    frame[:]=ui_background
    im=screens[kind]
    if kind=='prompt' and a<20:im=prompt_state(im,ease((u-.08)/.72))
    if kind=='plugin':im=plugin_state(im,u)
    card_max_w,card_max_h=680,630
    zoom=1+.035*ease(u)
    scale=min(card_max_w/im.width,card_max_h/im.height)*zoom
    card_w,card_h=round(im.width*scale),round(im.height*scale)
    top=round(505-card_h/2)
    # Slight spring-in on each screen change. The card never leaves the
    # safe central area.
    enter=ease(elapsed/.19)
    x=round((W-card_w)/2-9*(1-enter))
    top+=round(23*(1-enter))
    rgba=im.resize((card_w,card_h),Image.Resampling.LANCZOS).convert('RGBA')
    mask=Image.new('L',(card_w,card_h)); ImageDraw.Draw(mask).rounded_rectangle((0,0,card_w-1,card_h-1),radius=14,fill=255)
    rgba.putalpha(mask)
    shadow=Image.new('RGBA',(card_w+54,card_h+54)); sm=Image.new('L',shadow.size)
    ImageDraw.Draw(sm).rounded_rectangle((27,27,card_w+26,card_h+26),radius=15,fill=130)
    shadow.putalpha(sm.filter(ImageFilter.GaussianBlur(13)))
    alpha_overlay(frame,np.asarray(shadow),x-27,top-17)
    alpha_overlay(frame,np.asarray(rgba),x,top)
    if kind not in {'plugin','connector','connected','prompt'}:
        header=headers[kind]
        hw=652; hh=round(header.height*hw/header.width)
        hdr=np.asarray(header.resize((hw,hh),Image.Resampling.LANCZOS).convert('RGBA'))
        alpha_overlay(frame,hdr,(W-hw)/2,top-53)
    # Coordinates refer to actual source pixels. Natural accelerated curves
    # and brief dwell replace a constant-speed robotic cursor.
    pointer_paths={
      'plugin':((520,80),(138,163),(35,-40),.62),
      'connector':((480,95),(827,493),(-85,10),.78),
      'connected':((380,52),(676,283),(35,22),.65),
      'prompt':((500,142),(790,103),(-16,16),.82),
      'studio':((270,270),(421,616),(30,-30),.75),
      'inbox':((335,173),(363,167),(18,28),.50),
      'editor':((445,519),(679,605),(-30,-35),.6),
      'composer':((345,69),(165,194),(25,-32),.7),
    }
    if kind in pointer_paths:
        start,end,bend,finish=pointer_paths[kind]
        position=curve(start,end,(u-.08)/max(.1,finish-.08),bend)
        pos=(x+position[0]*scale,top+position[1]*scale)
        if 0<=position[0]<im.width and 0<=position[1]<im.height:
            draw_pointer(frame,pos)

def caption(frame,t,ui):
    i=bisect.bisect_right(caption_starts,t)-1
    if i<0:return
    a,b=groups[i]; finish=words[b]['end']
    if t>finish+.12:return
    age=t-caption_starts[i]
    amount=ease(age/.10)
    tile=caption_art(i)
    # Keep the text around the central safe zone, above social controls.
    y=760 if not ui else 820
    alpha_overlay(frame,tile,0,y+round((1-amount)*7),.72+.28*amount)

def compose_frame(bgr,t):
    frame=cv2.resize(bgr,(W,H),interpolation=cv2.INTER_CUBIC)
    ix=bisect.bisect_right(shot_starts,t)-1
    ui=ix>=0 and t<shots[ix][1]
    if ui:overlay_screen(frame,t,shots[ix])
    caption(frame,t,ui)
    return frame

def find_audio(parts):
    matches=[f for f in LIBRARY.rglob('*.mp3') if parts.lower() in f.name.lower()]
    if len(matches)!=1:raise ValueError((parts,[f.name for f in matches]))
    return matches[0]

@lru_cache(maxsize=35)
def decode(path):
    data=subprocess.check_output([FF,'-v','error','-i',str(path),'-ac','2','-ar','48000','-f','f32le','-'])
    return np.frombuffer(data,dtype=np.float32).reshape(-1,2).copy()

def mix_audio(duration):
    sr=48000; n=round(duration*sr)
    dialogue=decode(SOURCE)
    mix=np.zeros((n,2),np.float32); length=min(n,len(dialogue))
    mix[:length]=dialogue[:length]
    music=find_audio("A Journalist's Dream")
    track=decode(music); start=8*sr
    bed=track[start:start+n].copy()
    if len(bed)<n:bed=np.resize(bed,(n,2))
    rms=float(np.sqrt(np.mean(bed**2)));bed*=10**(-30/20)/max(rms,1e-6)
    fade_in=min(len(bed),round(.36*sr));fade_out=min(len(bed),round(.75*sr))
    bed[:fade_in]*=np.linspace(0,1,fade_in)[:,None]
    bed[-fade_out:]*=np.linspace(1,0,fade_out)[:,None]
    mix+=bed
    cues=[]
    def cue(t,part,offset,duration,gain,action):
        path=find_audio(part); audio=decode(path)
        segment=audio[round(offset*sr):round((offset+duration)*sr)].copy()
        if not len(segment):return
        peak=float(np.max(np.abs(segment)))
        segment*=gain/max(peak,1e-6)
        fade=min(round(.012*sr),len(segment)//2)
        if fade:segment[:fade]*=np.linspace(0,1,fade)[:,None]
        tail=min(round(.045*sr),len(segment)//2)
        if tail:segment[-tail:]*=np.linspace(1,0,tail)[:,None]
        pos=round(t*sr); sz=min(len(segment),n-pos)
        if sz>0:mix[pos:pos+sz]+=segment[:sz]
        cues.append(dict(time=round(t,3),file=str(path.relative_to(LIBRARY)),offset=offset,duration=duration,peak=gain,action=action))
    cue(.65,'Positive 03',0,.4,.11,'Hook emphasis')
    cue(3.63,'Short, Mid Freq, Tonal',.28,.63,.10,'Studio reveal')
    cue(5.82,'UI Menu, Very Short, Open 11',0,.45,.095,'Inbox reveal')
    cue(7.46,'Positive 05',0,.42,.09,'Analytics reveal')
    cue(10.40,'Generic, Air',.07,.45,.085,'Return to presenter')
    cue(11.75,'Short, Mid Freq, Dry 02',.26,.68,.10,'Claude tutorial')
    for i,kt in enumerate([12.05,12.18,12.27,12.42]):
        cue(kt,'Spacebar Press',.004,.12,.075,'Search typing')
    cue(12.95,'Mouse, Wireless',.17,.20,.12,'Choose iZop')
    cue(13.49,'UI Menu, Very Short, Open 16',.07,.4,.095,'Connector dialog')
    cue(14.93,'Mouse, Wireless',.70,.24,.13,'Continue')
    cue(15.37,'Digital Button Confirm',0,1.15,.10,'Connection confirmation')
    for i in range(24):
        kt=17.10+i*.065+math.sin(i*2.17)*.018
        cue(kt,'Spacebar Press',.004,.10,.065+(i%3)*.008,'Prompt typing')
    cue(19.23,'Mouse, Wireless',1.49,.24,.12,'Send prompt demonstration')
    cue(19.70,'Short, Mid Freq, Dry 01',.15,.48,.085,'Calendar reveal')
    cue(22.30,'Positive 03',0,.40,.09,'Write scripts')
    cue(23.11,'Transformation Activation 01',.09,.79,.085,'Generate media')
    cue(25.14,'Short, High Freq, Dry',.24,.35,.082,'Edit footage')
    cue(26.52,'UI Menu, Very Short, Open 11',0,.45,.09,'Manage comments')
    cue(29.03,'Click, UI Buttons, Confirm, Light',0,.67,.095,'Schedule posts')
    cue(33.04,'Positive, Shimmer, Bright',0,1.91,.11,'Comment iZop')
    peak=float(np.max(np.abs(mix)))
    if peak>.97:mix*=.97/peak
    (ROOT/'audio'/'Final sound cues.json').write_text(json.dumps(dict(music=str(music.relative_to(LIBRARY)),music_offset=8,cues=cues),indent=2),encoding='utf8')
    dest=ROOT/'audio/mixes'/'Edited mix.wav'
    subprocess.run([FF,'-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','pcm_s16le',str(dest)],input=mix.astype(np.float32).tobytes(),check=True)
    return dest

def render():
    cap=cv2.VideoCapture(str(SOURCE))
    frame_count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));duration=frame_count/FPS
    silent=VIDEO/'Claude Walkthrough - Picture.mp4'
    proc=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p',str(silent)],stdin=subprocess.PIPE)
    count=0
    try:
        while True:
            ok,bgr=cap.read()
            if not ok:break
            proc.stdin.write(compose_frame(bgr,count/FPS).tobytes())
            count+=1
    finally:
        cap.release();proc.stdin.close()
    if proc.wait()!=0:raise RuntimeError('Picture encoding failed')
    wav=mix_audio(count/FPS)
    target=VIDEO/'Claude x iZop - Final Reel.mp4'
    subprocess.run([FF,'-v','error','-y','-i',str(silent),'-i',str(wav),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',str(target)],check=True)
    print(f'Rendered {target.name}: {count/FPS:.2f}s, {target.stat().st_size:,} bytes')

if __name__=='__main__':render()
