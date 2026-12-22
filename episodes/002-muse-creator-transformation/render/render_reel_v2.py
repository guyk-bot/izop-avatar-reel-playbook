from pathlib import Path
from functools import lru_cache
import json, subprocess, wave, math
import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from paths import VIDEO, STUDIO, PLATES, MUSIC, system_font
FF=imageio_ffmpeg.get_ffmpeg_exe()
W,H,P=1080,1350,675
FPS=24
CUT_A,CUT_B,END=362/FPS,413/FPS,558/FPS
DELTA=CUT_B-CUT_A
DURATION=END-DELTA
FRAMES=round(DURATION*FPS)
cv2.setNumThreads(3)

def smooth(x):
    x=float(np.clip(x,0,1)); return x*x*(3-2*x)

def interpolate(a,b,k):
    k=smooth(k); return tuple(float(x)+(float(y)-float(x))*k for x,y in zip(a,b))

class Reader:
    def __init__(self,path):
        self.cap=cv2.VideoCapture(str(path))
        if not self.cap.isOpened(): raise RuntimeError(path)
        self.last=None; self.index=-1; self.frames=int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
    def frame(self,seconds):
        i=max(0,min(self.frames-1,round(seconds*FPS)))
        if i<self.index: self.cap.set(cv2.CAP_PROP_POS_FRAMES,i); self.index=i-1
        while self.index<i:
            ok,self.last=self.cap.read()
            if not ok: raise RuntimeError(f'Missing frame {i}')
            self.index+=1
        return self.last
    def close(self): self.cap.release()

master=Reader(VIDEO/'master.mp4')
upper=Reader(VIDEO/'upper.mp4')
menu=cv2.imread(str(STUDIO/'studio-model-menu.png'))
full=cv2.imread(str(STUDIO/'studio-reference-images.png'))
filled=cv2.imread(str(STUDIO/'studio-prompt-filled.png'))
plates=cv2.imread(str(PLATES))
assert all(im is not None for im in (menu,full,filled,plates))

def rect(im,cx,cy,width):
    height=width*P/W
    ih,iw=im.shape[:2]; width=min(width,iw);height=min(height,ih)
    x=max(0,min(iw-width,cx-width/2)); y=max(0,min(ih-height,cy-height/2))
    return (x,y,width,height)

def crop(im,cx,cy,width,pointer=None,click_age=-1):
    x,y,w,h=rect(im,cx,cy,width)
    out=cv2.getRectSubPix(im,(max(2,round(w)),max(2,round(h))),(x+w/2,y+h/2))
    out=cv2.resize(out,(W,P),interpolation=cv2.INTER_CUBIC)
    if pointer is not None:
        px=(pointer[0]-x)*W/w;py=(pointer[1]-y)*P/h
        if 8<px<W-30 and 8<py<P-35: cursor(out,px,py,click_age)
    return out

def panel(im):
    h,w=im.shape[:2]
    return crop(im,w/2,h/2,h*W/P)

def cursor(im,x,y,age=-1):
    x,y=round(x),round(y)
    if 0<=age<.32:
        radius=round(9+31*smooth(age/.32))
        ring=im.copy()
        cv2.circle(ring,(x,y),radius,(236,156,115),3,cv2.LINE_AA)
        a=.8*(1-age/.32); im[:]=cv2.addWeighted(ring,a,im,1-a,0)
    pts=np.array([(x,y),(x+2,y+28),(x+10,y+21),(x+17,y+35),(x+23,y+32),(x+16,y+17),(x+29,y+17)],np.int32)
    cv2.fillPoly(im,[pts],(255,255,255),cv2.LINE_AA)
    cv2.polylines(im,[pts],True,(24,22,31),2,cv2.LINE_AA)

# Composite the captured Studio interface into the approved MacBook plate.
plate=plates[:664].copy()
screen_quad=np.float32([[721,232],[1055,238],[1035,464],[701,433]])
mh,mw=menu.shape[:2]
screen_src=np.float32([[0,0],[mw-1,0],[mw-1,mh-1],[0,mh-1]])
warp=cv2.warpPerspective(menu,cv2.getPerspectiveTransform(screen_src,screen_quad),(plate.shape[1],plate.shape[0]))
green=((plate[:,:,1].astype(np.int16)-plate[:,:,0].astype(np.int16)>90)&
       (plate[:,:,1].astype(np.int16)-plate[:,:,2].astype(np.int16)>90)).astype(np.uint8)
plate[green>0]=warp[green>0]
ph,pw=plate.shape[:2]; pw_crop=ph*W/P
start_quad=screen_quad.copy();start_quad[:,0]=(start_quad[:,0]-(pw-pw_crop)/2)*W/pw_crop;start_quad[:,1]*=P/ph
end_quad=np.float32([[0,0],[W-1,0],[W-1,P-1],[0,P-1]])

def laptop_push(k):
    k=smooth(k)
    target=start_quad*(1-k)+end_quad*k
    transform=cv2.getPerspectiveTransform(screen_quad,np.float32(target))
    out=cv2.warpPerspective(plate,transform,(W,P),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if k>.90:
        a=smooth((k-.90)/.10);out=cv2.addWeighted(out,1-a,panel(menu),a,0)
    return out

def whip(im,amount):
    direction=1 if amount>=0 else -1; a=abs(amount);dx=a*140*direction
    out=cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,0]]),(W,P),borderMode=cv2.BORDER_REFLECT_101)
    kernel=max(1,round(1+90*a))|1
    return cv2.blur(out,(kernel,1))

def studio_demo(t):
    if t<9.12:
        return laptop_push((t-8.12)/1.00)
    if t<10.95:
        k=smooth((t-9.12)/.78)
        center=interpolate((menu.shape[1]/2,menu.shape[0]/2,menu.shape[1]),(430,780,850),k)
        pointer=interpolate((450,720),(176,785),(t-9.28)/.82)
        return crop(menu,*center,pointer=pointer,click_age=t-10.15)
    if t<11.46:
        # Show the genuine selected workflow and model before focusing on references.
        return crop(full,430,730,860,pointer=(170,720))
    if t<14.90:
        im=full.copy()
        # Reveal the three genuine thumbnail cards on their narrated beats.
        # All other interface pixels come directly from the live screenshot.
        cards=[(57,929,223,1095,12.00),(234,929,400,1095,13.0),(57,1106,223,1272,14.18)]
        for x0,y0,x1,y1,when in cards:
            if t<when: im[y0:y1,x0:x1]=im[910,450]
            elif t<when+.16:
                a=smooth((t-when)/.16); im[y0:y1,x0:x1]=np.round(im[y0:y1,x0:x1]*a+im[910,450]*(1-a)).astype(np.uint8)
        count=sum(t>=item[4] for item in cards)
        im[888:918,392:510]=im[910,450]
        cv2.putText(im,f'{count}/20 attached',(400,910),cv2.FONT_HERSHEY_SIMPLEX,.48,(118,115,115),1,cv2.LINE_AA)
        # Follow the attachment thumbnails in the real Studio form.
        center=interpolate((420,897,880),(430,1095,840),(t-11.46)/.7)
        if t<12.68: pointer=(139,1003);click=t-12.0
        elif t<13.75: pointer=(315,1003);click=t-13.0
        else: pointer=(139,1180);click=t-14.18
        return crop(im,*center,pointer=pointer,click_age=click)
    if t<18.55:
        im=filled.copy()
        progress=smooth((t-17.33)/.87)
        # Type on the actual textarea pixels, progressively revealing its lines.
        for i,(y0,y1) in enumerate([(435,464),(467,496),(499,528),(531,560)]):
            a=np.clip(progress*4-i,0,1); x=int(74+425*a)
            im[y0:y1,x:501]=full[y0:y1,x:501]
        return crop(im,390,492,760,pointer=(480,550))
    k=smooth((t-18.55)/.75)
    center=interpolate((430,2100,880),(400,2255,800),k)
    pointer=interpolate((425,2240),(282,2406),(t-18.85)/.65)
    im=crop(filled,*center,pointer=pointer,click_age=t-19.55)
    if t>20.06:
        a=.80*smooth((t-20.06)/.19)
        im=cv2.addWeighted(im,1-a,np.full_like(im,(248,238,245)),a,0)
    return im

def top(t):
    # The upper source has a third-of-a-second delay around the mascot entrance;
    # align the repeated words to the master, then preserve its CTA timing.
    if t<7.65:
        tu=float(np.interp(t,[0,5.96,6.28,7.65],[0,5.96,6.61,7.98]))
        return panel(upper.frame(tu))
    if t<8.12:
        k=(t-7.65)/.47
        if k<.5: return whip(panel(upper.frame(7.94)),smooth(k*2))
        return whip(laptop_push(0),-smooth((1-k)*2))
    if t<20.25: return studio_demo(t)
    return panel(upper.frame(8+(t-20.25)))

def lower(t):
    # Reframe above and to the right of Muse's original burned-in graphics.
    # Use the intact master face and speech at every retained frame.
    if 7.1<=t<20.4: x,y,w,h=325,0,760,475
    else: x,y,w,h=216,0,848,530
    im=master.frame(t)[y:y+h,x:x+w].copy()
    return cv2.resize(im,(W,P),interpolation=cv2.INTER_CUBIC)

# Timed against the actual canonical master, before the duplicate line is removed.
CAPTIONS=[
 (0,1.16,['No','charisma?'],1),(1.16,1.87,['Fixed.'],0),
 (1.9,2.94,['Boring','outfit?'],1),(2.94,3.62,['Upgraded.'],0),
 (3.72,4.59,['No','studio','lighting?'],2),(4.59,5.35,['Fixed.'],0),
 (5.39,6.42,['Need','a','better','set?'],3),(6.42,7.12,['Done.'],0),
 (7.15,8.10,["Here's",'how.'],1),(8.30,9.5,['Open','iZop','Studio.'],1),
 (9.67,11.40,['Select','Muse','Video','2.'],1),(11.6,12.92,['Add','your','photo,'],2),
 (12.97,13.96,['outfit,'],0),(13.97,15.08,['and','location.'],1),
 (17.2,18.13,['Paste','your','script'],2),(18.13,19.00,['and','hit'],1),
 (19.00,20.17,['generate.'],0),(20.46,21.29,['Comment','MUSE'],1),
 (21.29,22.22,["and","I'll","send","you"],2),(22.22,23.08,['the','full','guide.'],2)
]
@lru_cache(maxsize=40)
def font(size,bold=True):
    return ImageFont.truetype(system_font('segoeuib.ttf' if bold else 'segoeui.ttf'),size)

@lru_cache(maxsize=50)
def caption_tile(words,highlight):
    cap=Image.new('RGBA',(W,83)); d=ImageDraw.Draw(cap); f=font(52 if len(words)<4 else 47)
    widths=[d.textlength(x,font=f) for x in words];gap=d.textlength(' ',font=f)
    x=(W-sum(widths)-gap*(len(words)-1))/2
    for i,word in enumerate(words):
        d.text((x,55),word,font=f,anchor='ls',fill=(212,195,255,255) if i==highlight else (255,252,247,255),stroke_width=2,stroke_fill=(15,12,19,220))
        x+=widths[i]+gap
    return np.array(cap)

@lru_cache(maxsize=4)
def label_tile(label):
    im=Image.new('RGBA',(330,52)); d=ImageDraw.Draw(im);f=font(26)
    wid=d.textlength(label,font=f)
    d.rounded_rectangle((0,1,wid+28,48),radius=13,fill=(14,15,21,158))
    d.text((14,25),label,font=f,anchor='lm',fill=(255,255,255,245))
    return np.array(im)

def over(frame,tile,x,y):
    h,w=tile.shape[:2];roi=frame[y:y+h,x:x+w];a=tile[:,:,3:4].astype(np.float32)/255
    roi[:]=np.round(roi*(1-a)+tile[:,:,:3][:,:,::-1]*a).astype(np.uint8)

def source_time(t): return t if t<CUT_A else t+DELTA

def frame_at(t):
    s=source_time(t)
    up=top(s);down=lower(s)
    video=np.vstack((up,down))
    # A soft, narrow luminance gradient under the center caption preserves the image.
    gradient=np.linspace(0,.47,100,dtype=np.float32)
    video[P-100:P]=np.round(video[P-100:P]*(1-gradient[:,None,None])).astype(np.uint8)
    if s<7.65 or s>=20.25:
        over(video,label_tile('iZop AI'),36,32)
    over(video,label_tile('BASE AVATAR'),36,P+30)
    for start,end,words,highlight in CAPTIONS:
        if start<=s<end:
            over(video,caption_tile(tuple(words),highlight),0,P-79);break
    return video
