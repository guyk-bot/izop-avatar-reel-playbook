from pathlib import Path
from functools import lru_cache
import subprocess
import math
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import render_reel_v4 as base
import render_reel_v2 as previous

from paths import system_font
W,P,FPS=previous.W,previous.P,previous.FPS

def mix(a,b,k):
    return tuple(np.asarray(a)*(1-k)+np.asarray(b)*k)

def ease(x):
    x=float(np.clip(x,0,1))
    return x*x*x*(x*(x*6-15)+10)

def move(t,start,end,a,b,bend=(0,0),accel=1.0):
    u=ease(np.clip((t-start)/(end-start),0,1)**accel)
    a=np.array(a,dtype=float);b=np.array(b,dtype=float)
    c1=a+(b-a)*.28+np.array(bend,dtype=float)
    c2=a+(b-a)*.72+np.array(bend,dtype=float)*.55
    return tuple((1-u)**3*a+3*(1-u)**2*u*c1+3*(1-u)*u*u*c2+u**3*b)

@lru_cache(maxsize=16)
def mac_sprite(height,kind='arrow'):
    # The macOS pointer is a black filled arrow, thin white keyline and
    # subtle shadow. Render oversampled so it remains sharp at every zoom.
    scale=4
    h=height*scale
    if kind=='ibeam':
        w=round(height*.60)*scale
        canvas=Image.new('RGBA',(w+12*scale,h+12*scale))
        d=ImageDraw.Draw(canvas);cx=w//2+5*scale
        for color,stroke in [((255,255,255,245),4*scale),((18,18,18,255),2*scale)]:
            d.line([(cx,4*scale),(cx,h-2*scale)],fill=color,width=stroke)
            for y in (4*scale,h-2*scale):d.line([(cx-5*scale,y),(cx+5*scale,y)],fill=color,width=stroke)
        result=canvas.resize((canvas.width//scale,canvas.height//scale),Image.Resampling.LANCZOS)
        return np.array(result),(result.width//2,result.height//2)
    # Arrow tip is the exact hot spot; separate white outline and dark fill.
    f=h/29;points=np.float32([[2,1],[2,23],[8,17],[13,28],[17,26],[12,15],[22,15]])
    coords=[(round(x*f+3*scale),round(y*f+3*scale)) for x,y in points]
    canvas=Image.new('RGBA',(round(26*f)+9*scale,h+10*scale));d=ImageDraw.Draw(canvas)
    shadow=[(x+scale,y+scale) for x,y in coords]
    d.polygon(shadow,fill=(0,0,0,70))
    d.line(shadow+[shadow[0]],fill=(0,0,0,60),width=3*scale,joint='curve')
    d.polygon(coords,fill=(13,13,14,255))
    d.line(coords+[coords[0]],fill=(253,253,253,255),width=max(3,round(1.35*scale)),joint='curve')
    result=canvas.resize((canvas.width//scale,canvas.height//scale),Image.Resampling.LANCZOS)
    return np.array(result),(round((coords[0][0])/scale),round((coords[0][1])/scale))

def draw_cursor(frame,pointer,height=27,kind='arrow',opacity=1):
    if pointer is None:return frame
    x,y=pointer
    tile,hot=mac_sprite(int(height),kind)
    left=round(x)-hot[0];top=round(y)-hot[1]
    x0=max(0,left);y0=max(0,top);x1=min(W,left+tile.shape[1]);y1=min(P,top+tile.shape[0])
    if x0>=x1 or y0>=y1:return frame
    item=tile[y0-top:y1-top,x0-left:x1-left]
    region=frame[y0:y1,x0:x1]
    alpha=item[:,:,3:4].astype(np.float32)/255*opacity
    region[:]=np.round(region*(1-alpha)+item[:,:,:3][:,:,::-1]*alpha).astype(np.uint8)
    return frame

def screen_point(im,center,point):
    x,y,w,h=previous.rect(im,*center)
    return ((point[0]-x)*W/w,(point[1]-y)*P/h)

def view(im,center,pointer=None,panel_pointer=None,kind='arrow',opacity=1):
    frame=previous.crop(im,*center)
    if panel_pointer is None and pointer is not None:
        panel_pointer=screen_point(im,center,pointer)
    zoom=W/center[2]
    height=round(np.clip(20+6*zoom,23,30))
    return draw_cursor(frame,panel_pointer,height,kind,opacity)

# Show the actual form reflow as the thumbnails arrive. The mouse stays where
# the upload was clicked while a new card appears underneath it.
full=previous.full.copy()
filled=previous.filled
reference_states={}
for count in range(4):
    im=full.copy()
    if count<=2:
        shift=354 if count==0 else 177
        source=1277;destination=source-shift
        im[destination:im.shape[0]-shift,54:513]=full[source:,54:513]
        im[im.shape[0]-shift:,54:513]=255
    if count==1:im[928:1096,233:401]=255
    im[888:918,390:512]=255
    pil=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB))
    d=ImageDraw.Draw(pil);font=ImageFont.truetype(system_font('segoeui.ttf'),15)
    d.text((501,905),f'{count}/20 attached',font=font,fill=(125,123,125),anchor='rm')
    reference_states[count]=cv2.cvtColor(np.array(pil),cv2.COLOR_RGB2BGR)

def model_cursor(t):
    if t<9.53:return (542,640)
    if t<9.76:return move(t,9.53,9.76,(542,640),(473,722),(13,-7),.88)
    if t<9.84:return (473,722)
    if t<10.04:return move(t,9.84,10.04,(473,722),(168,785),(-8,17),1.08)
    if t<10.32:return (168,785)
    if t<11.30:return move(t,10.32,11.30,(168,785),(178,955),(-21,5),1.0)
    return (178,955)

def ref_cursor(t):
    if t<12.03:return (178,955)
    if t<12.28:return move(t,12.03,12.28,(178,955),(145,1004),(-5,-6),.86)
    if t<12.40:return (145,1004)
    if t<12.81:return move(t,12.40,12.81,(145,1004),(172,1134),(28,4),1.18)
    if t<13.03:return (172,1134)
    if t<13.42:return move(t,13.03,13.42,(172,1134),(317,1007),(31,-14),.94)
    if t<13.62:return (317,1007)
    if t<14.05:return move(t,13.62,14.05,(317,1007),(170,1133),(-14,20),1.04)
    if t<14.22:return (170,1133)
    if t<14.49:return move(t,14.22,14.49,(170,1133),(137,1180),(-9,-5),.89)
    return (137,1180)

def reference_center(t):
    if t<11.80:return mix((430,780,850),(420,1000,840),ease((t-10.25)/1.55))
    if t<12.35:return mix((420,1000,840),(430,1060,840),ease((t-11.80)/.55))
    if t<14.10:return (430,1060,840)
    return mix((430,1060,840),(430,1095,840),ease((t-14.10)/.38))

def prompt_pixels(t):
    im=filled.copy()
    progress=previous.smooth((t-17.33)/.87)
    for i,(y0,y1) in enumerate([(435,464),(467,496),(499,528),(531,560)]):
        a=np.clip(progress*4-i,0,1);x=int(74+425*a)
        im[y0:y1,x:501]=full[y0:y1,x:501]
    return im

prompt_center=(390,492,760)
reference_end=(430,1095,840)
scroll_point=screen_point(reference_states[3],reference_end,(137,1180))
prompt_target=screen_point(reference_states[3],prompt_center,(196,476))
prompt_pointer_out=screen_point(filled,prompt_center,(525,574))

def top(t):
    if t<9.48 or t>=20.25:return base.top(t)
    if t<9.76:
        center=mix((base.initial.shape[1]/2,base.initial.shape[0]/2,base.initial.shape[1]),(430,730,1000),ease((t-9.48)/.28))
        return view(base.initial,center,model_cursor(t))
    if t<10.25:
        center=mix((430,730,1000),(430,780,850),ease((t-9.76)/.29))
        pointer=model_cursor(t)
        # Hover follows the actual pointer entering the top row.
        entered=previous.smooth((t-9.97)/.065)
        im=cv2.addWeighted(base.normal_menu,1-entered,base.hover_menu,entered,0)
        return view(im,center,pointer)
    if t<11.46:
        center=reference_center(t)
        return view(reference_states[0],center,model_cursor(t))
    if t<14.62:
        center=reference_center(t)
        if t<12.00:count=0
        elif t<13.00:count=1
        elif t<14.18:count=2
        else:count=3
        return view(reference_states[count],center,ref_cursor(t))
    if t<15.08:
        # Simulate smooth page scrolling: cursor keeps its display position
        # while the form moves below it, then moves into the prompt field.
        center=mix(reference_end,prompt_center,ease((t-14.62)/.36))
        pointer=scroll_point if t<14.95 else move(t,14.95,15.08,scroll_point,prompt_target,(8,-4),.94)
        return view(reference_states[3],center,panel_pointer=pointer,kind='ibeam' if t>=15.04 else 'arrow')
    if t<18.55:
        im=prompt_pixels(t)
        if t<17.38:pointer=prompt_target;kind='ibeam'
        elif t<17.84:pointer=move(t,17.38,17.84,prompt_target,prompt_pointer_out,(14,-19),1.04);kind='arrow'
        else:pointer=prompt_pointer_out;kind='arrow'
        return view(im,prompt_center,panel_pointer=pointer,kind=kind)
    # Scroll down to the Generate controls, leaving the pointer steady on
    # the viewport until the scroll finishes, then let it approach the button.
    gen_center=(400,2255,800)
    if t<19.08:
        center=mix(prompt_center,gen_center,ease((t-18.55)/.53))
        return view(filled,center,panel_pointer=prompt_pointer_out)
    goal=screen_point(filled,gen_center,(282,2406))
    pointer=move(t,19.08,19.44,prompt_pointer_out,goal,(-13,-15),.91)
    im=view(filled,gen_center,panel_pointer=pointer)
    if t>20.06:
        a=.80*previous.smooth((t-20.06)/.19)
        im=cv2.addWeighted(im,1-a,np.full_like(im,(248,238,245)),a,0)
    return im

previous.top=top
