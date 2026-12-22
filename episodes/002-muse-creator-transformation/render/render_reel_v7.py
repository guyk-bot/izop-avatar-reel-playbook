from pathlib import Path
from functools import lru_cache
import subprocess, math
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import render_reel_v5 as base
import render_reel_v2 as previous

from paths import LATO, WENDY, system_font
W,H,P,FPS=previous.W,previous.H,previous.P,previous.FPS
BODONI=Path(system_font('BOD_BI.TTF'))
AGENCY=Path(system_font('AGENCYB.TTF'))
# Remove the old attachment notification from the captured actual form.
for im in (base.filled,base.full,previous.filled,previous.full):
    im[2454:2551,55:509]=255
source=base.filled
button_texture=source[2370:2443,57:506].copy()
BH,BW=button_texture.shape[:2]
mask=Image.new('L',(BW,BH),0);d=ImageDraw.Draw(mask)
d.rounded_rectangle((0,0,BW-1,BH-1),radius=18,fill=255)
button_alpha=np.array(mask)
button_screen=source.copy()
button_screen[2367:2447,53:510]=255
GEN_CENTER=(400,2255,800)
gp0=base.screen_point(source,GEN_CENTER,(57,2370))
gp1=base.screen_point(source,GEN_CENTER,(506,2443))
BUTTON_WIDTH=gp1[0]-gp0[0];BUTTON_HEIGHT=gp1[1]-gp0[1]
BUTTON_CENTER=((gp0[0]+gp1[0])/2,(gp0[1]+gp1[1])/2)
source_points=np.float32([[0,0],[BW-1,0],[BW-1,BH-1],[0,BH-1]])

def fade_screen(im,alpha,color):
    return cv2.addWeighted(im,1-alpha,np.full_like(im,color),alpha,0)

def button_geometry(t):
    # A small on-the-spot press and bounce around the original button center.
    if t<19.63:
        p=previous.smooth((t-19.55)/.08)
        return (BUTTON_CENTER[0],BUTTON_CENTER[1]+2*p,1-.025*p,0,0)
    if t<19.77:
        p=base.ease((t-19.63)/.14)
        return (BUTTON_CENTER[0]+2*p,BUTTON_CENTER[1]+2-10*p,.975+.065*p,-.4*p,0)
    if t<19.98:
        p=base.ease((t-19.77)/.21)
        return (BUTTON_CENTER[0]+2*(1-p),BUTTON_CENTER[1]-8*(1-p),1.04-.04*p,-.4*(1-p),0)
    return (BUTTON_CENTER[0],BUTTON_CENTER[1],1,0,0)

def floating_button(frame,t):
    cx,cy,scale,angle,tilt=button_geometry(t)
    w=BUTTON_WIDTH*scale;h=BUTTON_HEIGHT*scale
    corners=np.float32([[-w/2,-h/2],[w/2,-h/2*(1-tilt)],[w/2,h/2*(1-tilt)],[-w/2,h/2]])
    rad=math.radians(angle);rot=np.float32([[math.cos(rad),-math.sin(rad)],[math.sin(rad),math.cos(rad)]])
    corners=corners@rot.T+np.float32([cx,cy])
    transform=cv2.getPerspectiveTransform(source_points,corners)
    rgba=button_texture.astype(np.float32)
    # A soft diagonal reflection runs over the actual brand-purple button.
    if 19.66<t<20.10:
        phase=(t-19.66)/.44
        xx,yy=np.meshgrid(np.arange(BW),np.arange(BH))
        streak=np.exp(-((xx-yy*.80-(phase*(BW+140)-65))/48)**2)*.14
        rgba=rgba*(1-streak[:,:,None])+255*streak[:,:,None]
    rgb=cv2.warpPerspective(rgba,transform,(W,P),flags=cv2.INTER_CUBIC)
    matte=cv2.warpPerspective(button_alpha,transform,(W,P),flags=cv2.INTER_LINEAR).astype(np.float32)/255
    lift=previous.smooth((t-19.63)/.14)*(1-previous.smooth((t-19.77)/.21))
    offset=np.float32([[1,0,0],[0,1,round(2+6*lift)]])
    shade=cv2.warpAffine(matte,offset,(W,P),borderMode=cv2.BORDER_CONSTANT)
    shade=cv2.GaussianBlur(shade,(0,0),3+5*lift)*(.10+.15*lift)
    frame=np.round(frame*(1-shade[:,:,None])).astype(np.uint8)
    glow=cv2.GaussianBlur(matte,(0,0),10)*(.02+.07*lift)
    frame=np.round(frame*(1-glow[:,:,None])+np.float32([245,179,184])*glow[:,:,None]).astype(np.uint8)
    frame=np.clip(np.round(frame*(1-matte[:,:,None])+rgb*matte[:,:,None]),0,255).astype(np.uint8)
    return frame

def top(t):
    if t<19.55 or t>=20.25:return base.top(t)
    bg=previous.crop(button_screen,*GEN_CENTER)
    bg=floating_button(bg,t)
    # Leave the mouse near the clicked button as it gently settles.
    pointer=(BUTTON_CENTER[0]+12*previous.smooth((t-19.85)/.24),BUTTON_CENTER[1]+4*previous.smooth((t-19.85)/.24))
    base.draw_cursor(bg,pointer,26)
    if t>=20.12:
        incoming=base.top(20.25)
        k=previous.smooth((t-20.12)/.13)
        bg=cv2.addWeighted(bg,1-k,incoming,k,0)
    return bg

@lru_cache(maxsize=48)
def font(path,size):
    return ImageFont.truetype(str(path),size)

def mask_text(words,highlight,light,answer):
    # Three complementary styles: editorial Bodoni accent, clean Lato body,
    # and compact cinematic display lettering for the punchline answers.
    if answer:
        elements=[(' '.join(words).upper(),font(AGENCY,90),'answer')]
    else:
        elements=[]
        for i,word in enumerate(words):
            if i==highlight:
                if word.casefold()=='izop':f=font(WENDY,64)
                elif word.casefold()=='muse':f=font(LATO,65)
                else:f=font(BODONI,72 if len(words)<=2 else 65)
                elements.append((word,f,'accent'))
            else:elements.append((word,font(LATO,55 if len(words)<=3 else 49),'body'))
    d=ImageDraw.Draw(Image.new('L',(1,1)))
    gap=14 if len(elements)<4 else 12
    widths=[d.textlength(word,font=f) for word,f,_ in elements]
    total=sum(widths)+gap*(len(elements)-1)
    if total>920:
        scale=920/total
        elements=[(word,font(f.path,max(30,round(f.size*scale))),style) for word,f,style in elements]
        widths=[d.textlength(word,font=f) for word,f,_ in elements]
        total=sum(widths)+gap*(len(elements)-1)
    return elements,widths,total,gap

@lru_cache(maxsize=80)
def caption_tile(words,highlight,light,answer):
    height=112;im=Image.new('RGBA',(W,height))
    elements,widths,total,gap=mask_text(words,highlight,light,answer)
    required=Image.new('L',(W,height))
    x=(W-total)/2;baseline=88
    for (word,f,style),width in zip(elements,widths):
        # Shallow shadow, fine keyline and warm/brand tones selected for the
        # actual background, maintaining readability in the light Studio UI.
        glyph=Image.new('L',(W,height));gd=ImageDraw.Draw(glyph)
        gd.text((x,baseline),word,font=f,anchor='ls',fill=255,stroke_width=0)
        if light:
            outline=(255,250,255,220)
            color=(44,44,67) if style=='body' else (93,61,201)
            shade=(89,74,128,125)
        else:
            outline=(24,20,27,215)
            color=(255,249,235) if style=='body' else (252,204,134)
            if style=='accent' and word.casefold().strip('.,!?') in ('muse','izop'):color=(222,204,255)
            shade=(10,12,24,185)
        if answer:
            # A restrained cream-to-amber dimensional face gives the
            # one-word transformations their own editorial impact.
            shadow=Image.new('RGBA',(W,height));sd=ImageDraw.Draw(shadow)
            for off in (7,6,5,4,3):
                sd.text((x+off*.47,baseline+off*.65),word,font=f,anchor='ls',fill=(108,61,30,228),stroke_width=1,stroke_fill=(45,28,20,215))
            im=Image.alpha_composite(im,shadow)
            yy=np.linspace(0,1,height)[:,None]
            top_color=np.float32([255,246,216]);bottom_color=np.float32([245,177,89])
            # The text body spans the lower half of the tile.
            grad=np.clip((yy-.22)/.64,0,1)
            rgb=np.tile((top_color*(1-grad)+bottom_color*grad)[:,None,:],(1,W,1)).astype(np.uint8)
            outline_mask=glyph.filter(ImageFilter.MaxFilter(5))
            under=Image.new('RGBA',(W,height),(36,24,27,0));under.putalpha(outline_mask)
            im=Image.alpha_composite(im,under)
            layer=Image.fromarray(np.dstack((rgb,np.array(glyph))),'RGBA')
            im=Image.alpha_composite(im,layer)
        else:
            shadow_mask=Image.new('L',(W,height));sd=ImageDraw.Draw(shadow_mask)
            sd.text((x+1,baseline+4),word,font=f,anchor='ls',fill=shade[3],stroke_width=2,stroke_fill=shade[3])
            shadow_mask=shadow_mask.filter(ImageFilter.GaussianBlur(2.5))
            shadow=Image.new('RGBA',(W,height),shade[:3]+(0,));shadow.putalpha(shadow_mask)
            im=Image.alpha_composite(im,shadow)
            layer=Image.new('RGBA',(W,height));ld=ImageDraw.Draw(layer)
            ld.text((x,baseline),word,font=f,anchor='ls',fill=color+(255,),stroke_width=2,stroke_fill=outline)
            im=Image.alpha_composite(im,layer)
        x+=width+gap
    return np.array(im)

def frame_at(t):
    s=previous.source_time(t)
    up=top(s);down=previous.lower(s)
    if 20.4<=s<20.5:  # Reframe until the original tutorial text has fully disappeared.
        down=cv2.resize(previous.master.frame(s)[0:475,325:1085],(W,P),interpolation=cv2.INTER_CUBIC)
    video=np.vstack((up,down))
    # On the actual light Studio UI use dark/lavender typography with a
    # lighter backing; in the cinematic footage use ivory and warm amber.
    light=9.67<=s<19.0
    gradient=np.linspace(0,.12 if light else .43,115,dtype=np.float32)
    video[P-115:P]=np.round(video[P-115:P]*(1-gradient[:,None,None])).astype(np.uint8)
    for start,end,words,highlight in previous.CAPTIONS:
        if start<=s<end:
            answer=len(words)==1 and words[0].casefold().strip('.') in ('fixed','upgraded','done')
            tile=caption_tile(tuple(words),highlight,light,answer).copy()
            # Tiny eased vertical entrance and opacity; no nervous scale changes.
            appear=previous.smooth((s-start)/.10);fade=previous.smooth((end-s)/.055)
            alpha=max(.25,appear)*max(.32,fade)
            tile[:,:,3]=np.round(tile[:,:,3]*alpha).astype(np.uint8)
            offset=round((1-appear)*5)
            previous.over(video,tile,0,P-108+offset)
            break
    return video
