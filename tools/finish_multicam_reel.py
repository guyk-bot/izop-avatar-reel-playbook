"""Finish the approved 25 fps avatar master with a second camera and word-timed graphics."""
from functools import lru_cache
from pathlib import Path
import json
import math
import subprocess
import tempfile

import av
import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import wave

from project_paths import CASE as ROOT, BUILD as QA
MASTER = ROOT / "video/magi-2-primary-take.mp4"
INSERT = ROOT / "video/magi-2-over-shoulder.mp4"
OUT = QA / "composite-pre-tightening.mp4"
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
W,H,FPS = 1080,1920,25
GOLD = "#ffd38a"
CREAM = "#fff8e9"
cv2.setNumThreads(3)

@lru_cache(maxsize=48)
def font(name, size):
    import os
    windows = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / (name + ".ttf")
    if windows.exists():
        return ImageFont.truetype(str(windows),size)
    fallback = {
        "georgiab": "DejaVuSerif-Bold.ttf", "impact": "DejaVuSansCondensed-Bold.ttf",
        "segoeui": "DejaVuSans.ttf", "segoeuib": "DejaVuSans-Bold.ttf",
    }
    try:
        return ImageFont.truetype(fallback.get(name,"DejaVuSans.ttf"),size)
    except OSError:
        return ImageFont.load_default(size)

report = json.loads((ROOT / "captions/source-word-timing.json").read_text(encoding="utf-8"))
words = []
for part in report["speech"]:
    for item in part["words"]:
        word=item["word"].strip()
        word={"iZOP":"iZop","added":"edited","Magi":"MAGI-2","Here's":"Here's","I'll":"I'll"}.get(word,word)
        if word=="video" and item["start"]>19:word="VIDEO"
        if word=="2" and words[-1][0]=="MAGI-2" or word=="GPT" and words[-1][0]=="ChatGPT":
            words[-1][2]=item["end"]
            continue
        words.append(["ChatGPT" if word=="chat" and item["start"]<15 else word,item["start"],item["end"]])

# Each line is a complete reading unit. Set its start from the actual spoken word.
counts=[4,2,4,2,2, 3,3, 4,2, 4, 2,1,4, 4,2,3, 4,3, 4, 2,4,3]
groups=[]
i=0
for n in counts:
    group=words[i:i+n]
    if group: groups.append(group)
    i+=n
assert i==len(words), (len(words),[(g[0][1]," ".join(w[0] for w in g)) for g in groups])
timeline=[]
for i,g in enumerate(groups):
    following=groups[i+1][0][1] if i+1<len(groups) else report['seconds']
    timeline.append((g[0][1], min(following,g[-1][2]+(.48 if i==len(groups)-1 else .24)),g))

def ease(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def composite(frame, layer, x, y):
    h,w=layer.shape[:2]
    x0,y0,x1,y1=max(x,0),max(y,0),min(W,x+w),min(H,y+h)
    if x0>=x1 or y0>=y1:return
    patch=layer[y0-y:y1-y,x0-x:x1-x]
    alpha=patch[:,:,3:4].astype(np.float32)/255.
    roi=frame[y0:y1,x0:x1]
    roi[:]=np.round(roi*(1-alpha)+patch[:,:,:3]*alpha).astype(np.uint8)

@lru_cache(maxsize=200)
def caption_tile(tokens,active):
    f=font("georgiab",57)
    def widths(): return [round(f.getlength(s)) for s in tokens]
    lengths=widths()
    if sum(lengths)+(len(lengths)-1)*16>860:
        f=font("georgiab",48)
        lengths=widths()
    width=sum(lengths)+(len(lengths)-1)*16+24
    im=Image.new("RGBA",(width,96))
    draw=ImageDraw.Draw(im)
    x=12
    for j,s in enumerate(tokens):
        draw.text((x+1,61),s,font=f,anchor="ls",fill="#161511",stroke_width=4,stroke_fill="#161511")
        draw.text((x,57),s,font=f,anchor="ls",fill=GOLD if j==active else CREAM,stroke_width=2,stroke_fill="#251e1e")
        x+=lengths[j]+16
    return np.asarray(im)

def textured_title(s,max_width=820):
    size=172
    f=font("impact",size)
    if f.getlength(s)>max_width: f=font("impact",int(size*max_width/f.getlength(s)))
    bb=f.getbbox(s)
    im=Image.new("RGBA",(bb[2]-bb[0]+36,bb[3]-bb[1]+36))
    d=ImageDraw.Draw(im)
    d.text((18-bb[0],18-bb[1]),s,font=f,fill=CREAM,stroke_width=1,stroke_fill="#fff5dc")
    return im

def surface(im):
    face=np.asarray(im.convert("RGBA")).copy()
    side=face.copy()
    side[:,:,:3]=[150,82,32]
    return face,side

def corners(w,h,cx,cy,yaw,pitch,z):
    a,b=np.deg2rad([yaw,pitch])
    pts=[]
    for x,y in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]:
        rx=x*np.cos(a)+z*np.sin(a)
        rz=-x*np.sin(a)+z*np.cos(a)
        ry=y*np.cos(b)-rz*np.sin(b)
        depth=y*np.sin(b)+rz*np.cos(b)
        k=1550/(1550-depth)
        pts.append([cx+rx*k,cy+ry*k])
    return np.float32(pts)

def warp(frame,img,pts,opacity):
    h,w=img.shape[:2]
    px,py=np.floor(pts.min(axis=0)).astype(int)-2
    sx,sy=np.ceil(pts.max(axis=0)).astype(int)+2
    dst=pts-np.float32([px,py])
    matrix=cv2.getPerspectiveTransform(np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]]),dst)
    tile=cv2.warpPerspective(img,matrix,(sx-px,sy-py),flags=cv2.INTER_LINEAR)
    if opacity<1:tile[:,:,3]=np.rint(tile[:,:,3]*opacity).astype(np.uint8)
    composite(frame,tile,px,py)

def object3d(frame,surf,cx,cy,yaw,pitch,opacity,depth):
    face,side=surf
    h,w=face.shape[:2]
    for z in range(-depth,0,4):
        pts=corners(w,h,cx-z*.30,cy-z*.38,yaw,pitch,z)
        warp(frame,side,pts,opacity)
    warp(frame,face,corners(w,h,cx,cy,yaw,pitch,0),opacity)

titles={s:surface(textured_title(s)) for s in ("FULL CREW","SOLO.","MAGI-2","VIDEO")}
def hero(frame,s,t,start,end,y):
    p=ease((t-start)/.22)
    fade=min(p,ease((end-t)/.13))
    angle=-13+10*p+4*(t-start)/(end-start)
    object3d(frame,titles[s],515,y+(1-p)*20,angle,-5,fade,23)

def card_image():
    original=Image.open(ROOT/"references/avatar-reference-sheet.png").convert("RGB")
    original=original.crop((32,232,1048,1518))
    original.thumbnail((748,948),Image.Resampling.LANCZOS)
    w,h=original.size
    tile=Image.new("RGBA",(w+30,h+30))
    d=ImageDraw.Draw(tile)
    d.rounded_rectangle((0,0,w+29,h+29),radius=18,fill=CREAM,outline="#f2d8a9",width=3)
    tile.paste(original,(15,15))
    return surface(tile)
sheet=card_image()

def caption(frame,t):
    for start,end,g in timeline:
        if start<=t<end:
            content=tuple(w[0] for w in g)
            if content in [("full","crew"),("MAGI-2",)]:
                return
            if content == ("do","it","solo."):
                if t >= g[2][1]:
                    return
                content = content[:2]
            a=max((j for j,w in enumerate(g) if w[1]<=t),default=0)
            tile=caption_tile(content,a)
            if t < 6.1:
                y = 914
            elif 7.80 <= t < 9.72:
                y = 1415
            elif 13.60 <= t < 18.24:
                y = 1348
            else:
                y = 1292
            composite(frame,tile,(W-tile.shape[1])//2-12,y)
            return

def decorate(frame,t):
    from animate_social_distribution import START, END, demo

    if START <= t < END:
        demo(frame,t)
    if 7.80<=t<9.72:
        p=ease((t-7.80)/.20)
        opacity=min(p,ease((9.72-t)/.16))
        blurred=cv2.GaussianBlur(cv2.resize(frame,(135,240)),(13,13),0)
        base=cv2.resize(blurred,(W,H)).astype(np.float32)*.38
        frame[:]=cv2.addWeighted(frame,1-opacity,base.astype(np.uint8),opacity,0)
        object3d(frame,sheet,518+18*(1-p),852+18*(1-p),-13+12*p+3*(t-8),3,opacity,12)
    if 2<=t<3.35:hero(frame,"FULL CREW",t,2,3.35,1128)
    if 4.56<=t<5.65:hero(frame,"SOLO.",t,4.56,5.65,1115)
    if 10.30<=t<11.10:hero(frame,"MAGI-2",t,10.30,11.10,1100)
    if 19.95<=t<22.16:hero(frame,"VIDEO",t,19.95,22.20,1140)
    caption(frame,t)

def media_audio(path,sr=48000):
    out=subprocess.check_output([ffmpeg,"-v","error","-i",str(path),"-vn","-ac","2","-ar",str(sr),"-f","f32le","pipe:1"])
    return np.frombuffer(out,np.float32).reshape(-1,2).copy()

def mix(path):
    sr=48000
    effects=ROOT/"audio/effects"
    cues=json.loads((effects/"cues.json").read_text(encoding="utf-8"))
    speech=media_audio(MASTER)
    fx=np.zeros_like(speech)
    for cue in cues:
        t=cue["edit_start"]
        duration=cue["source_window"]
        level=cue["pre_mix_peak_dbfs"]
        source=effects/cue["file"]
        audio=media_audio(source)
        power=np.max(np.abs(audio),axis=1)
        onset=np.flatnonzero(power>max(.001,float(power.max())*.09))[0]
        source_start = max(0,onset-int(.012*sr))
        if duration is None:
            seg = audio[source_start:].copy()
        else:
            seg = audio[source_start:source_start+round(sr*duration)].copy()
        seg*=10**(level/20)/max(np.abs(seg).max(),.001)
        if duration is not None:
            n=min(len(seg)//3,round(sr*.075))
            seg[-n:]*=np.linspace(1,0,n)[:,None]
        n=min(len(seg)//4,120)
        seg[:n]*=np.linspace(0,1,n)[:,None]
        start=round(t*sr)
        fx[start:start+len(seg)]+=seg
    combined=speech+fx
    peak=np.abs(combined).max()
    combined*=min(1,.966/peak)
    with wave.open(str(path),'wb') as output:
        output.setparams((2,2,sr,0,'NONE','not compressed'))
        output.writeframes(np.int16(combined*32767).tobytes())
    print("Master and SFX RMS / output peak dB:",[round(float(20*np.log10(v)),1) for v in [np.sqrt(np.mean(speech**2)),np.sqrt(np.mean(fx**2)),np.max(np.abs(combined))]],flush=True)

def render():
    with tempfile.TemporaryDirectory(dir=QA) as temp:
        mixed=Path(temp)/"mix.wav"
        mix(mixed)
        stage=Path(temp)/"final.mp4"
        command=[ffmpeg,"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","25","-i","pipe:0","-i",str(mixed),"-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart","-t","22.16",str(stage)]
        with av.open(str(MASTER)) as cam, av.open(str(INSERT)) as bcam, subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
            pickup=iter(bcam.decode(video=0))
            for index,frame in enumerate(cam.decode(video=0)):
                t=index/FPS
                if 325<=index<450:frame=next(pickup)
                rgb=frame.to_ndarray(format="rgb24")
                decorate(rgb,t)
                encoder.stdin.write(rgb.tobytes())
            encoder.stdin.close()
            if encoder.wait():raise RuntimeError("Export failed")
        with av.open(str(stage)) as out:
            assert out.streams.video[0].frames==554 and len(out.streams.audio)==1
        stage.replace(OUT)

if __name__=="__main__":
    render()
