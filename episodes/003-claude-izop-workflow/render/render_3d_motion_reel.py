from pathlib import Path
from functools import lru_cache
import bisect, json, math, re, subprocess, os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parents[1]
VIDEO=ROOT/'video'
ASSETS=ROOT/'motion3d'
SOURCE=VIDEO/'HappyWan - Complete Avatar Preview (Updated CTA).mp4'
FF=imageio_ffmpeg.get_ffmpeg_exe()
LIBRARY=ROOT/'audio'/'library'
SOCIALS=ROOT/'references'/'social-logos'
W,H,FPS=720,1280,24
SOCIAL_START=29.52
SOCIAL_FIRST=.56
SOCIAL_STEP=.24
SOCIAL_SEQUENCE=[
    ('instagram',(145,817),'Positive 05',0,.30,.13),
    ('tiktok',(243,797),'Cartoon, Pop, Small Lid',.025,.24,.12),
    ('youtube',(477,797),'Positive 03',0,.30,.13),
    ('facebook',(573,817),'UI Menu, Very Short, Open 11',0,.31,.115),
    ('threads',(548,927),'Click, UI Buttons, Confirm, Light',0,.30,.12),
    ('linkedin',(360,939),'UI Menu, Very Short, Open 16',.07,.30,.115),
    ('x',(172,927),'Mouse, Wireless',.70,.24,.11)
]
BOLD=Path(os.environ.get('IZOP_DISPLAY_FONT','C:/Windows/Fonts/GILLUBCD.TTF'))
BODY=Path(os.environ.get('IZOP_BODY_FONT','C:/Windows/Fonts/FRADMCN.TTF'))
transcript=json.loads(SOURCE.with_suffix('.transcript.json').read_text(encoding='utf8'))
alignment=json.loads((ROOT/'captions'/'Caption forced alignment.json').read_text(encoding='utf8'))
words=alignment['words']
script=transcript['expected'].split()
assert len(words)==len(script)==89

def smooth(x):
    x=float(np.clip(x,0,1))
    return x*x*(3-2*x)

def entry(t,a,b,fade=.20):
    return min(smooth((t-a)/fade),smooth((b-t)/fade))

def overlay(frame, rgba, cx,cy,opacity=1):
    if opacity<=0:return
    h,w=rgba.shape[:2]
    x,y=round(cx-w/2),round(cy-h/2)
    x0,y0=max(0,x),max(0,y)
    x1,y1=min(W,x+w),min(H,y+h)
    if x0>=x1 or y0>=y1:return
    src=rgba[y0-y:y1-y,x0-x:x1-x]
    alpha=src[:,:,3:4].astype(np.float32)*(opacity/255)
    roi=frame[y0:y1,x0:x1]
    roi[:]=np.round(roi*(1-alpha)+src[:,:,:3][:,:,::-1]*alpha).astype(np.uint8)

def glow(frame,center,rx,ry,color,strength):
    if strength<=0:return
    cx,cy=center
    x0=max(0,int(cx-rx*2));x1=min(W,int(cx+rx*2+1))
    y0=max(0,int(cy-ry*2));y1=min(H,int(cy+ry*2+1))
    if x0>=x1 or y0>=y1:return
    yy,xx=np.mgrid[y0:y1,x0:x1]
    g=np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2)*2)*strength
    r=frame[y0:y1,x0:x1]
    r[:]=(r*(1-g[:,:,None])+np.array(color[::-1],np.float32)*g[:,:,None]).clip(0,255).astype(np.uint8)

@lru_cache(maxsize=20)
def asset_frames(name):
    frames=[np.asarray(Image.open(ASSETS/name/f'{i:02}.png').convert('RGBA')) for i in range(8)]
    action_dir=ASSETS/(name+'_action')
    action=[np.asarray(Image.open(action_dir/f'{i:02}.png').convert('RGBA')) for i in range(14)] if all((action_dir/f'{i:02}.png').exists() for i in range(14)) else []
    ys,xs=np.nonzero(np.max(np.stack([f[:,:,3] for f in frames+action]),axis=0)>8)
    x0,x1=max(0,xs.min()-4),min(384,xs.max()+5)
    y0,y1=max(0,ys.min()-4),min(384,ys.max()+5)
    return ([f[y0:y1,x0:x1].copy() for f in frames],[f[y0:y1,x0:x1].copy() for f in action])

def render_asset(frame,name,center,size,t,opacity=1,phase=0,tilt=0):
    if opacity<=0.001 or size<=1:return
    frames,action=asset_frames(name)
    # The feature-specific 3D geometry animation is played first, then
    # transitions into the physical pose loop for a gentle floating orbit.
    if action and t<.98:
        index=2+11*min(1,t/.98)
        i=int(index);k=index-i
        a,b=action[i],action[min(13,i+1)]
    elif action and t<1.13:
        a,b=action[-1],frames[3];k=smooth((t-.98)/.15)
    else:
        index=(3+(t-1.13)*2.25)%8 if action else (t*2.5+phase)%8
        i=int(index);k=index-i
        a,b=frames[i],frames[(i+1)%8]
    rgba=cv2.addWeighted(a,1-k,b,k,0)
    h,w=rgba.shape[:2]; scale=size/max(w,h)
    rgba=cv2.resize(rgba,(max(1,round(w*scale)),max(1,round(h*scale))),interpolation=cv2.INTER_CUBIC)
    if tilt:
        rgba=np.array(Image.fromarray(rgba).rotate(tilt,Image.Resampling.BICUBIC,expand=True))
    # Keep physical objects floating, with a soft contact-style shadow.
    shadow=rgba.copy();shadow[:,:,:3]=(13,10,22)
    shadow[:,:,3]=np.asarray(Image.fromarray(shadow[:,:,3]).filter(ImageFilter.GaussianBlur(max(2,size*.045))))//3
    overlay(frame,shadow,center[0]+4,center[1]+11,opacity*.85)
    overlay(frame,rgba,*center,opacity)

def icon_pop(frame,name,center,size,t,start,end,phase=0):
    e=entry(t,start,end,.18)
    if e<=0:return
    local=t-start
    pop=smooth(local/.23)
    scale=.76+.24*pop+.065*math.sin(math.pi*smooth(local/.48))*(1-smooth(local/.48))
    pos=(center[0],center[1]+19*(1-pop)+4*math.sin(local*3.5+phase))
    glow(frame,pos,size*.75,size*.55,(67,45,116),.13*e)
    render_asset(frame,name,pos,size*scale,local,e,phase)

def path_points(a,b,progress,bend=0):
    p=float(np.clip(progress,0,1))
    pts=[]
    for u in np.linspace(0,p,max(2,round(35*p))):
        x=a[0]+(b[0]-a[0])*u;y=a[1]+(b[1]-a[1])*u+bend*4*u*(1-u)
        pts.append((round(x),round(y)))
    return pts

def beam(frame,a,b,t,progress,opacity=1,bend=-20,color=(255,215,76)):
    if progress<=0 or opacity<=0:return
    pts=path_points(a,b,progress,bend)
    tile=Image.new('RGBA',(W,H));d=ImageDraw.Draw(tile)
    d.line(pts,fill=(*color,round(44*opacity)),width=10,joint='curve')
    d.line(pts,fill=(*color,round(220*opacity)),width=3,joint='curve')
    if progress>.1:
        u=(t*1.15)%1 if progress>=.999 else progress
        pulse=path_points(a,b,u,bend)[-1]
        d.ellipse((pulse[0]-5,pulse[1]-5,pulse[0]+5,pulse[1]+5),fill=(255,250,203,round(220*opacity)))
    overlay(frame,np.array(tile),W/2,H/2)

@lru_cache(maxsize=20)
def social_image(name):
    im=Image.open(SOCIALS/f'{name}.png').convert('RGBA')
    a=np.asarray(im,dtype=np.float32)/255
    rgb=a[:,:,:3];alpha=a[:,:,3]
    if name in ('threads','x'):
        alpha*=np.clip((rgb.min(axis=2)-.55)/.45,0,1)
        # Restrict to the original glyph, omitting white outside the black circle.
        yy,xx=np.mgrid[0:im.height,0:im.width]
        alpha*=((xx-im.width/2)**2+(yy-im.height/2)**2)<(im.width*.43)**2
        rgb[:]=(.95,.95,.98)
    elif name=='tiktok':
        v=rgb.max(axis=2);alpha*=np.clip((v-.06)/.94,0,1)
    elif name in ('facebook','linkedin'):
        # Use the glyph itself rather than adding a new square border.
        alpha*=np.clip((rgb.min(axis=2)-.65)/.35,0,1)
        rgb[:]=(.18,.56,1) if name=='facebook' else (.12,.58,.94)
    im=Image.fromarray(np.round(a*255).astype(np.uint8))
    box=im.getbbox()
    return np.asarray(im.crop(box)) if box else np.asarray(im)

def plane_transform(width,height,center,yaw,pitch,roll,depth=0):
    x,y=center
    corners=np.array([[-width/2,-height/2,depth],[width/2,-height/2,depth],[width/2,height/2,depth],[-width/2,height/2,depth]],dtype=np.float32)
    ya,pi,ro=map(math.radians,(yaw,pitch,roll))
    Ry=np.array([[math.cos(ya),0,math.sin(ya)],[0,1,0],[-math.sin(ya),0,math.cos(ya)]])
    Rx=np.array([[1,0,0],[0,math.cos(pi),-math.sin(pi)],[0,math.sin(pi),math.cos(pi)]])
    Rz=np.array([[math.cos(ro),-math.sin(ro),0],[math.sin(ro),math.cos(ro),0],[0,0,1]])
    points=corners@(Rz@Rx@Ry).T
    perspective=850/(850-points[:,2])
    return (points[:,:2]*perspective[:,None]+np.array([x,y])).astype(np.float32)

def warp_layer(frame,rgba,corners,opacity=1):
    h,w=rgba.shape[:2]
    src=np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]])
    x0=max(0,math.floor(corners[:,0].min())-2);y0=max(0,math.floor(corners[:,1].min())-2)
    x1=min(W,math.ceil(corners[:,0].max())+3);y1=min(H,math.ceil(corners[:,1].max())+3)
    if x0>=x1 or y0>=y1:return
    mat=cv2.getPerspectiveTransform(src,corners-np.array([x0,y0],np.float32))
    warped=cv2.warpPerspective(rgba,mat,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
    overlay(frame,warped,(x0+x1)/2,(y0+y1)/2,opacity)

def social(frame,name,center,size,t,opacity,phase):
    if opacity<=0:return
    if name=='instagram':
        render_asset(frame,'instagram',center,size,t,opacity,phase)
        return
    rgba=social_image(name).copy()
    h,w=rgba.shape[:2];scale=size/max(w,h);w,h=w*scale,h*scale
    # Reflective side faces and a glossy front give each existing brand
    # glyph a small physical thickness, without perimeter borders.
    side=rgba.copy();side[:,:,:3]=(side[:,:,:3].astype(np.float32)*.40+14).astype(np.uint8)
    yaw=math.sin(t*2.2+phase)*19;pitch=math.cos(t*1.8+phase)*13;roll=math.sin(phase)*8
    for depth in (-6,-3):
        warp_layer(frame,side,plane_transform(w,h,(center[0]+2,center[1]+3),yaw,pitch,roll,depth),opacity)
    yy,xx=np.mgrid[0:rgba.shape[0],0:rgba.shape[1]].astype(np.float32)
    shine=np.exp(-((xx/rgba.shape[1]+.45*yy/rgba.shape[0]-(.5+.35*math.sin(t*2+phase)))/.17)**2)*.21
    rgba[:,:,:3]=np.clip(rgba[:,:,:3]*(.86+.14*(1-yy[:,:,None]/rgba.shape[0]))+(255-rgba[:,:,:3])*shine[:,:,None],0,255).astype(np.uint8)
    warp_layer(frame,rgba,plane_transform(w,h,center,yaw,pitch,roll),opacity)

# All captions use the measured word timings. The type treatment is
# deliberately bold and compact with warm white body words and vivid accents.
groups=[(0,1),(2,3),(4,6),(7,9),(10,12),(13,15),(16,17),(18,20),
        (21,23),(24,26),(27,28),(29,31),(32,34),(35,36),(37,41),
        (42,45),(46,49),(50,51),(52,55),(56,58),(59,60),(61,64),
        (65,67),(68,70),(71,72),(73,75),(76,80),(81,82),(83,85),(86,88)]
caption_starts=[words[a]['start']-.035 for a,b in groups]
accents={'claude','annihilated','instagram','manage','entire','workflow','engagement','analytics','set','plugins','izop','connector','free','analyze','performance','plan','scripts','generate','videos','edit','comments','messages','schedule','socials','comment','link'}
def clean(word):return re.sub(r'[^a-z0-9]','',word.lower())
@lru_cache(maxsize=100)
def fnt(path,size):return ImageFont.truetype(str(path),size)

def text_mask(text,font,width,height,x,baseline,stroke=0):
    mask=Image.new('L',(width,height));d=ImageDraw.Draw(mask)
    d.text((x,baseline),text,font=font,fill=255,anchor='ls',stroke_width=stroke,stroke_fill=255)
    return mask

def caption_word(show,marked,key,f,width,height,x,baseline):
    face=text_mask(show,f,W,height,x,baseline)
    layer=Image.new('RGBA',(W,height))
    shadow=text_mask(show,f,W,height,x+1,baseline+4,3).filter(ImageFilter.GaussianBlur(1.8))
    shadow_layer=Image.new('RGBA',(W,height),(12,10,17,0))
    shadow_layer.putalpha(shadow)
    layer=Image.alpha_composite(layer,shadow_layer)
    outline=text_mask(show,f,W,height,x,baseline,1)
    outline_layer=Image.new('RGBA',(W,height),(20,15,25,0))
    outline_layer.putalpha(outline)
    layer=Image.alpha_composite(layer,outline_layer)
    yy,xx=np.mgrid[0:height,0:W].astype(np.float32)
    if key=='instagram':
        u=np.clip((xx-x)/max(1,width),0,1)
        stops=[(0,(255,176,32)),(.31,(248,61,102)),(.69,(222,34,169)),(1,(153,70,242))]
        rgb=np.stack([np.interp(u,[s[0] for s in stops],[s[1][c] for s in stops]) for c in range(3)],axis=2).astype(np.uint8)
    else:
        color=(242,130,76) if key=='claude' else ((255,224,45) if marked and key!='annihilated' else (255,250,244))
        v=np.clip((yy-(baseline-57))/70,0,1)[:,:,None]
        c=np.array(color,np.float32)
        rgb=np.clip(c[None,None,:]*(.96+.06*(1-v)),0,255).astype(np.uint8)
        rgb=np.broadcast_to(rgb,(height,W,3)).copy()
    fg=Image.fromarray(np.dstack((rgb,np.asarray(face))),'RGBA')
    return Image.alpha_composite(layer,fg)

@lru_cache(maxsize=90)
def caption_layers(group):
    a,b=groups[group]
    specs=[]
    size=53 if b-a<=2 else 47
    if a in (0,2):size=61
    if a==81:size=64
    for i in range(a,b+1):
        w=script[i].replace(',','').replace('.','')
        key=clean(w);marked=key in accents and key not in {'manage','comment'}
        show=w.upper() if marked and key not in ('claude','instagram','izop') else w
        if key=='claude':show='Claude'
        if key=='instagram':show='Instagram'
        if key=='izop':show='iZop'
        specs.append((i,show,marked,key))
    d=ImageDraw.Draw(Image.new('L',(1,1)))
    # The workflow phrase replaces the previous 3D animation entirely.
    # Keep both rows centered and give WORKFLOW a larger display weight.
    if a==7:
        rows=[(specs[:2],75,72),(specs[2:],94,164)]
        height=198
    elif a==10:
        rows=[(specs[:2],75,82),(specs[2:],91,176)]
        height=210
    elif a==68:
        rows=[(specs[:2],66,65),(specs[2:],81,147)]
        height=183
    else:
        rows=[(specs,size,79)]
        height=120
    layers=[];brand_icon=None
    for row,row_size,baseline in rows:
        reserve=66 if a==18 else 0
        def fonts(sz):
            return [fnt(BOLD if marked else BODY,sz+(3 if marked else 0)) for _,_,marked,_ in row]
        fs=fonts(row_size)
        widths=[d.textlength(spec[1],font=f) for spec,f in zip(row,fs)]
        while sum(widths)+10*(len(widths)-1)+reserve>608:
            row_size-=2;fs=fonts(row_size)
            widths=[d.textlength(spec[1],font=f) for spec,f in zip(row,fs)]
        x=(W-sum(widths)-10*(len(widths)-1)-reserve)/2
        for (i,show,marked,key),f,width in zip(row,fs,widths):
            layer=caption_word(show,marked,key,f,width,height,x,baseline)
            bbox=layer.getbbox()
            if bbox:layers.append((i,np.asarray(layer.crop(bbox)),bbox))
            x+=width+10
        if a==18:brand_icon=(x+24,baseline-24)
    return layers,brand_icon

def captions(frame,t,position):
    i=bisect.bisect_right(caption_starts,t)-1
    if i<0:return
    a,b=groups[i]
    hold=.27 if a in (7,10,18,68) else .18
    if t>words[b]['end']+hold:return
    if a==7:position=702
    if a==10:position=714
    if a==68:position=925
    layers,brand_icon=caption_layers(i)
    for index,layer,box in layers:
        e=smooth((t-words[index]['start']+.035)/.070)
        if e<=0:continue
        cx=(box[0]+box[2])/2
        cy=position+(box[1]+box[3])/2+2*(1-e)
        overlay(frame,layer,cx,cy,e)
    if brand_icon is not None:
        start=words[20]['start']-.035
        e=smooth((t-start)/.13)
        if e>0:render_asset(frame,'claude',(brand_icon[0],position+brand_icon[1]),54*(.84+.16*e),max(0,t-start),e,1)

# Claude walkthrough remains an authentic interface capture. Its relevant
# controls are displayed above the speaking presenter on a floating 3D card.
def capture(name,rect=None):
    im=Image.open(ROOT/'references/claude-captures'/name).convert('RGB')
    return im.crop(rect) if rect else im
modal=capture('02-add-custom-connector.png')
# Show focused, genuine screen excerpts of the URL field and Continue
# control, in a compact card suitable for a phone-sized viewer.
connector_card=Image.new('RGB',(900,316),modal.getpixel((2,2)))
connector_card.paste(modal.crop((0,0,900,240)),(0,0))
connector_card.paste(modal.crop((0,465,900,541)),(0,240))
claude_cards={
    'plugins':capture('01-plugin-search.png',(302,24,1143,263)),
    'connector':connector_card,
    'connected':capture('03-connector-connected.png',(305,42,1130,402)),
    'prompt':capture('04-real-claude-prompt.png')
}

@lru_cache(maxsize=3)
def cursor():
    ss=4;points=[(2,1),(2,24),(8,17),(13,28),(17,26),(12,15),(22,15)]
    pts=[(round((x+3)*ss),round((y+3)*ss)) for x,y in points]
    im=Image.new('RGBA',(32*ss,37*ss));d=ImageDraw.Draw(im)
    d.polygon([(x+ss,y+ss) for x,y in pts],fill=(0,0,0,105))
    d.polygon(pts,fill=(12,12,13,255));d.line(pts+[pts[0]],fill='white',width=5,joint='curve')
    return np.asarray(im.resize((32,37),Image.Resampling.LANCZOS))

def move_pointer(a,b,u,bend):
    u=smooth(u);a,b=np.array(a),np.array(b);c=a+(b-a)*.35+np.array(bend)
    return (1-u)**2*a+2*(1-u)*u*c+u*u*b

def typing_prompt(im,u):
    out=im.copy();d=ImageDraw.Draw(out);src=im.copy()
    d.rectangle((8,13,812,66),fill=im.getpixel((11,15)))
    if u<.78:
        right=round(12+800*u/.78)
        if right>12:out.paste(src.crop((12,13,right,40)),(12,13))
    else:
        out.paste(src.crop((12,13,812,40)),(12,13))
        right=round(12+145*(u-.78)/.22)
        out.paste(src.crop((12,40,right,66)),(12,40))
    return out

def screenshot_card(frame,name,t,start,end):
    u=np.clip((t-start)/(end-start),0,1);appear=smooth((t-start)/.22)
    im=claude_cards[name].copy();original_size=im.size
    if name=='prompt':im=typing_prompt(im,smooth((u-.02)/.82))
    if name=='plugins' and u<.40:
        d=ImageDraw.Draw(im)
        right=min(108,round(62+46*smooth(u/.40)))
        d.rectangle((right,88,108,116),fill=im.getpixel((110,101)))
    # Sharp, close crops and a restrained 3D tilt maintain readability.
    maxw,maxh=610,300
    factor=min(maxw/im.width,maxh/im.height)*(1+.020*smooth(u))
    w,h=round(im.width*factor),round(im.height*factor)
    center=(W/2+8*(1-appear),235+15*(1-appear))
    card=im.resize((w,h),Image.Resampling.LANCZOS).convert('RGBA')
    mask=Image.new('L',(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=13,fill=255);card.putalpha(mask)
    mat=np.asarray(card)
    yaw=-12*(1-appear)+3*math.sin(u*math.pi)
    pitch=8*(1-appear)-2
    roll=-3*(1-appear)
    side=mat.copy();side[:,:,:3]=np.array([24,23,36],np.uint8)
    for z in (-11,-7,-3):
        warp_layer(frame,side,plane_transform(w,h,(center[0]+2,center[1]+5),yaw,pitch,roll,z),appear)
    warp_layer(frame,mat,plane_transform(w,h,center,yaw,pitch,roll),appear)
    if u>.12:
        paths={'plugins':((530,106),(96,166),(30,-20)), 'connector':((505,136),(828,275),(-70,20)), 'connected':((450,70),(665,278),(26,16)), 'prompt':((480,125),(790,101),(10,-28))}
        a,b,bend=paths[name];pos=move_pointer(a,b,(u-.12)/.67,bend)
        px=center[0]-w/2+pos[0]*factor;py=center[1]-h/2+pos[1]*factor
        if pos[0]<original_size[0] and pos[1]<original_size[1]:
            overlay(frame,cursor(),px+11,py+15,appear)

# Blend the top of the original studio image into the extended dark area
# when the on-screen subject is translated down. No face is re-generated.
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
violet=np.exp(-(((xx-620)/470)**2+((yy-270)/760)**2))
blue=np.exp(-(((xx-60)/540)**2+((yy-650)/780)**2))
backdrop=(np.array([17,14,13],np.float32)+violet[:,:,None]*np.array([31,7,20],np.float32)+blue[:,:,None]*np.array([12,7,1],np.float32)).clip(0,255).astype(np.uint8)
def lower_avatar(frame,t):
    shift=round(275*min(smooth((t-11.25)/.35),smooth((18.0-t)/.40)))
    if shift<=0:return frame
    out=backdrop.copy()
    crop=frame[:H-shift]
    out[shift:]=crop
    feather=min(48,crop.shape[0])
    blend=np.linspace(0,1,feather)[:,None,None]
    out[shift:shift+feather]=np.round(backdrop[shift:shift+feather]*(1-blend)+crop[:feather]*blend).astype(np.uint8)
    return out

def hook(frame,t):
    if t>2.5:return False
    ea=entry(t,.11,2.52,.18);eb=entry(t,1.56,2.52,.20)
    y=825; x1,x2=229,485
    beam(frame,(x1+54,y),(x2-55,y),t,smooth((t-1.38)/.54),min(ea,eb),-17,(251,189,77))
    icon_pop(frame,'claude',(x1,y),150,t,.11,2.52,1.1)
    icon_pop(frame,'instagram',(x2,y),152,t,1.56,2.52,3.0)
    return True

def features(frame,t):
    # Each graphic is introduced at its spoken verb or featured noun.
    for a,b,name,phase in [
        (6.14,7.60,'engagement',3.0),
        (20.32,22.03,'calendar',1.5),(22.40,23.47,'document',1.0),
        (23.56,25.65,'media',3.5),(25.75,26.92,'edit',1.4),
        (27.00,29.39,'messages',3.5)
    ]:
        if a<=t<b:
            center=(360,830 if t<11 else 864)
            size=230 if t<11 else 204
            if name=='messages':center=(360,850);size=150
            icon_pop(frame,name,center,size,t,a,b,phase)
            return True
    if SOCIAL_START<=t<33.03:
        a,b=SOCIAL_START,33.03
        e=entry(t,a,b,.20)
        elapsed=t-a
        # The calendar becomes the hub and sends content to each brand.
        progress=smooth((elapsed-.35)/.58)
        center=(360,863+7*progress)
        size=203-87*progress
        icon_pop(frame,'calendar',center,size,t,a,b,2.1)
        for j,(name,end,*_) in enumerate(SOCIAL_SEQUENCE):
            delay=SOCIAL_FIRST+j*SOCIAL_STEP
            local=elapsed-delay
            appear=smooth(local/.32)*e
            if appear<=0:continue
            point=tuple(np.array(center)+(np.array(end)-np.array(center))*smooth(local/.42))
            beam(frame,center,end,t,smooth(local/.34),appear*.65,(-1)**j*12,(208,184,255))
            social(frame,name,point,66 if name!='x' else 60,t,appear,j*.88)
        return True
    return False

def compose(bgr,t,*,show_caption=True,show_hook=True):
    frame=cv2.resize(bgr,(W,H),interpolation=cv2.INTER_CUBIC)
    flow=11.25<=t<18.0
    if flow:
        frame=lower_avatar(frame,t)
        for a,b,name in [(11.58,13.52,'plugins'),(13.52,15.40,'connector'),(15.40,16.81,'connected'),(16.81,17.86,'prompt')]:
            if a<=t<b:
                screenshot_card(frame,name,t,a,b)
                if name in ('plugins','connected'):
                    # A small physical identity next to the real connection
                    # panel makes the relationship immediately recognizable.
                    if name=='plugins':icon_pop(frame,'claude',(104,119),76,t,a,b,.9)
                    else:icon_pop(frame,'link',(616,118),90,t,a,b,2)
                break
        if show_caption: captions(frame,t,968)
        return frame
    active=(hook(frame,t) if show_hook else False) if t<2.52 else features(frame,t)
    if show_caption: captions(frame,t,980 if SOCIAL_START<=t<33.03 else (958 if active or t>=33.18 else 761))
    return frame

def find_audio(part):
    matches=[f for f in LIBRARY.rglob('*.mp3') if part.lower() in f.name.lower()]
    if len(matches)!=1:raise ValueError((part,[f.name for f in matches]))
    return matches[0]
@lru_cache(maxsize=35)
def decode(path):
    raw=subprocess.check_output([FF,'-v','error','-i',str(path),'-ac','2','-ar','48000','-f','f32le','-'])
    return np.frombuffer(raw,dtype=np.float32).reshape(-1,2).copy()

def mix_audio(duration):
    sr=48000;n=round(duration*sr)
    speech=decode(SOURCE);mix=np.zeros((n,2),np.float32)
    length=min(n,len(speech));mix[:length]=speech[:length]
    music=find_audio("A Journalist's Dream");bed=decode(music)[8*sr:8*sr+n].copy()
    if len(bed)<n:bed=np.resize(bed,(n,2))
    rms=float(np.sqrt(np.mean(bed**2)));bed*=10**(-30/20)/max(rms,1e-6)
    up=min(len(bed),round(.3*sr));down=min(len(bed),round(.65*sr))
    bed[:up]*=np.linspace(0,1,up)[:,None];bed[-down:]*=np.linspace(1,0,down)[:,None]
    mix+=bed;cues=[]
    def cue(t,part,offset,duration,gain,action):
        path=find_audio(part);src=decode(path)
        segment=src[round(offset*sr):round((offset+duration)*sr)].copy()
        if not len(segment):return
        segment*=gain/max(float(np.max(np.abs(segment))),1e-6)
        head=min(round(.01*sr),len(segment)//2);tail=min(round(.045*sr),len(segment)//2)
        if head:segment[:head]*=np.linspace(0,1,head)[:,None]
        if tail:segment[-tail:]*=np.linspace(1,0,tail)[:,None]
        pos=round(t*sr);length=min(len(segment),n-pos)
        if length>0:mix[pos:pos+length]+=segment[:length]
        cues.append(dict(time=round(t,3),action=action,file=str(path.relative_to(LIBRARY)),offset=offset,duration=duration,peak=gain))
    cue(.13,'Positive 03',0,.40,.12,'Claude appears')
    cue(1.57,'Short, Mid Freq, Tonal',.28,.63,.10,'Instagram flies in')
    cue(1.94,'Positive, Shimmer, Bright',0,1.05,.095,'Claude to Instagram connection')
    cue(6.17,'UI Menu, Very Short, Open 11',0,.45,.10,'Engagement icon')
    cue(words[20]['start'],'Positive 03',0,.30,.11,'Claude logo after caption')
    cue(11.30,'Short, Mid Freq, Dry 02',.26,.68,.105,'Presenter moves below connection flow')
    for i,t in enumerate([12.03,12.15,12.30,12.43]):
        cue(t,'Spacebar Press',.004,.12,.068,'Search typing')
    cue(12.95,'Mouse, Wireless',.17,.20,.12,'Open matching connector')
    cue(13.52,'UI Menu, Very Short, Open 16',.07,.40,.10,'Connector dialog')
    cue(14.94,'Mouse, Wireless',.70,.24,.13,'Continue')
    cue(15.40,'Digital Button Confirm',0,1.12,.105,'Connected')
    for i in range(12):
        cue(16.93+i*.057+math.sin(i*2.17)*.012,'Spacebar Press',.004,.10,.064,'Claude prompt typing')
    cue(17.69,'Mouse, Wireless',1.49,.24,.10,'Prompt action')
    cue(20.35,'Positive 05',0,.42,.10,'Calendar plan')
    cue(22.43,'Positive 03',0,.40,.10,'Script document')
    cue(23.59,'Transformation Activation 01',.09,.79,.09,'Image and video generation')
    cue(25.78,'Short, High Freq, Dry',.24,.35,.10,'Editing')
    cue(27.03,'UI Menu, Very Short, Open 11',0,.45,.10,'Comments and messages')
    cue(29.55,'Click, UI Buttons, Confirm, Light',0,.67,.10,'Schedule')
    for i,(name,_,part,offset,duration,gain) in enumerate(SOCIAL_SEQUENCE):
        cue(SOCIAL_START+SOCIAL_FIRST+i*SOCIAL_STEP+.045,part,offset,duration,gain,f'{name} icon appearance')
    cue(33.12,'Positive, Shimmer, Bright',0,1.91,.12,'Comment iZop')
    peak=np.max(np.abs(mix))
    if peak>.97:mix*=.97/peak
    (ROOT/'audio'/'Caption timing revision sound cues.json').write_text(json.dumps(dict(music=str(music.relative_to(LIBRARY)),musicOffset=8,cues=cues),indent=2),encoding='utf8')
    wav=ROOT/'audio/mixes'/'Caption timing revision mix.wav'
    subprocess.run([FF,'-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','pcm_s16le',str(wav)],input=mix.astype(np.float32).tobytes(),check=True)
    return wav

def preview():
    cap=cv2.VideoCapture(str(SOURCE))
    ts=[.4,2.1,3.95,5.47,6.9,8.25,10.12,12.8,14.6,16.2,18.85,20.9,24.35,26.18,27.96,31.9,34.04,35.5]
    canvas=Image.new('RGB',(1350,1140),(18,18,21));d=ImageDraw.Draw(canvas)
    for j,t in enumerate(ts):
        cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,bgr=cap.read()
        if not ok:continue
        pic=Image.fromarray(cv2.cvtColor(compose(bgr,t),cv2.COLOR_BGR2RGB))
        pic.thumbnail((215,350))
        x=j%6*225+(225-pic.width)//2;y=j//6*380
        canvas.paste(pic,(x,y));d.text((x,y+351),f'{t:.1f}s',fill='white')
    canvas.save(ROOT/'qa'/'Caption timing revision preview.jpg',quality=92)
    cap.release()

def render():
    cap=cv2.VideoCapture(str(SOURCE))
    picture=VIDEO/'Caption timing revision picture.mp4'
    proc=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p',str(picture)],stdin=subprocess.PIPE)
    i=0
    try:
        while True:
            ok,bgr=cap.read()
            if not ok:break
            proc.stdin.write(compose(bgr,i/FPS).tobytes());i+=1
    finally:
        cap.release();proc.stdin.close()
    if proc.wait()!=0:raise RuntimeError('Video encode failed')
    wav=mix_audio(i/FPS)
    final=VIDEO/'Claude x iZop - 3D Motion Reel v3.mp4'
    subprocess.run([FF,'-v','error','-y','-i',str(picture),'-i',str(wav),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',str(final)],check=True)
    print(f'Rendered {i/FPS:.2f}s, {final.stat().st_size:,} bytes',flush=True)

if __name__=='__main__':
    import sys
    if '--preview' in sys.argv:preview()
    else:render()
