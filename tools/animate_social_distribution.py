"""Show the Codex scheduling prompt and fan out the Reel to the connected platforms."""
from functools import cached_property
from dataclasses import dataclass
import sys

import av
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

import animate_codex_screenshots as codex
import finish_multicam_reel as reel

START = 11.80
CHAT_SHIFT = 1.80
DISTRIBUTE = 16.64
END = 19.29
PROMPT = "to schedule this video across all my socials."

@dataclass(frozen=True)
class Destination:
    name: str
    icon: str
    position: tuple[int,int]
    yaw: float
    pitch: float
    roll: float

    @cached_property
    def surfaces(self):
        face = clean_logo(self.icon)
        side = face.copy()
        side[:, :, :3] = np.clip(face[:, :, :3] * .39 + 21, 0, 255)
        shadow = Image.fromarray(face[:, :, 3]).filter(ImageFilter.GaussianBlur(8))
        soft = np.zeros_like(face)
        soft[:, :, 3] = np.asarray(shadow) // 3
        return face, side, soft


DESTINATIONS = (
    Destination("Instagram", "instagram", (234,647), -21, 12, -7),
    Destination("TikTok", "tiktok", (813,647), 18, -13, 8),
    Destination("YouTube", "youtube", (234,853), 26, 8, -5),
    Destination("Facebook", "facebook", (813,853), -18, 14, 6),
    Destination("Threads", "threads", (234,1058), -20, -15, 8),
    Destination("LinkedIn", "linkedin", (813,1058), 22, -8, -6),
    Destination("X", "x", (523,1199), -16, 16, -9),
)


def clean_logo(name):
    path = reel.ROOT / "references/social-icons" / (name + ".png")
    icon = np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32) / 255
    rgb, alpha = icon[:, :, :3], icon[:, :, 3]
    yy, xx = np.mgrid[0:alpha.shape[0], 0:alpha.shape[1]]

    if name == "instagram":
        # The provided raster has white only outside these rounded corners.
        corner = (abs(xx - 71.5) > 42) & (abs(yy - 71.5) > 42)
        opacity = np.clip(1 - rgb.min(axis=2), 0, 1)
        unmatte = np.clip((rgb - (1-opacity[:, :, None])) /
                          np.maximum(.001, opacity[:, :, None]), 0, 1)
        rgb[corner] = unmatte[corner]
        alpha[corner] *= opacity[corner]
    elif name in {"x", "threads"}:
        # Preserve the white letterforms only, excluding their baked-in tiles.
        internal = (xx-72)**2+(yy-72)**2 < 60**2
        alpha[:] *= rgb.min(axis=2) * internal
        rgb[:] = [ .92, .94, .97 ]
    elif name == "tiktok":
        opacity = rgb.max(axis=2)
        rgb[:] = rgb / np.maximum(.001, opacity[:, :, None])
        alpha[:] *= np.clip((opacity-.022)/.978, 0, 1)
    elif name in {"facebook", "linkedin"}:
        # Extract the original white glyph before applying its brand color.
        alpha[:] *= np.clip((rgb.min(axis=2) - .62) / .38, 0, 1)
        rgb[:] = [.15,.57,1.] if name == "facebook" else [.08,.53,.94]

    result = Image.fromarray(np.rint(icon * 255).astype(np.uint8))
    result = ImageOps.contain(result.crop(result.getbbox()), (110,106),
                              Image.Resampling.LANCZOS)
    padded = Image.new("RGBA", (130,124))
    padded.alpha_composite(result, ((130-result.width)//2,(124-result.height)//2))
    return np.asarray(padded)


def glossy_face(original, phase):
    face = original.copy()
    y, x = np.mgrid[0:face.shape[0], 0:face.shape[1]].astype(np.float32)
    y /= face.shape[0]
    x /= face.shape[1]
    light = .11 * (1-y)
    sweep = np.exp(-((x + .53*y - phase)/.18)**2) * .23
    highlight = (light + sweep)[:, :, None]
    rgb = face[:, :, :3].astype(np.float32)
    # Lift highlights and give white marks enough tonal variation to read as polished.
    steel = .79 + .20 * (1-y[:, :, None])
    face[:, :, :3] = np.clip(rgb * steel + (255 - rgb * steel) * highlight, 0, 255)
    return face


def tilted_plane(w, h, center, yaw, pitch, roll, depth):
    points = reel.corners(w,h,*center,yaw,pitch,depth)
    a = np.deg2rad(roll)
    rotation = np.array(((np.cos(a), -np.sin(a)),(np.sin(a), np.cos(a))))
    return ((points-center) @ rotation.T + center).astype(np.float32)


def floating_logo(frame,dest,x,y,appear,time,opacity):
    front,side,shadow=dest.surfaces
    center=(x,y+round(14*(1-appear)))
    h,w=front.shape[:2]
    wobble=np.sin(time*2.5)*5
    yaw=dest.yaw*(1-.55*appear)+wobble
    pitch=dest.pitch+np.sin(time*1.8+dest.roll)*4
    roll=dest.roll*(1-.3*appear)+np.sin(time*2.35)*4
    opacity*=appear
    soft=shadow.copy()
    soft[:,:,3]=np.rint(soft[:,:,3]*opacity).astype(np.uint8)
    reel.composite(frame,soft,x-w//2,center[1]-h//2+10)
    for z in (-13,-9,-5,-2):
        shifted=(center[0]+round(z*.34),center[1]-round(z*.32))
        points=tilted_plane(w,h,shifted,yaw,pitch,roll,z)
        reel.warp(frame,side,points,opacity)
    front=glossy_face(front,.60+.32*np.sin(time*1.9+dest.yaw*.05))
    points=tilted_plane(w,h,center,yaw,pitch,roll,0)
    reel.warp(frame,front,points,opacity)


def composer(t):
    panel=Image.new("RGB",(983,514),codex.BACK)
    # The crop starts at the top edge of the composer, below the device strip.
    composer_crop=codex.CHAT.crop((0,92,codex.CHAT.width,codex.CHAT.height))
    panel.paste(composer_crop,(18,262))
    draw=ImageDraw.Draw(panel)
    sent=t>=codex.SENT
    if sent:
        draw.rounded_rectangle((159,62,922,192),26,fill="#343434")
        codex.text(draw,189,87,"Use",31)
        panel.paste(codex.CHIP,(247,82))
        codex.text(draw,190,136,PROMPT,31)
        codex.text(draw,56,295,"Do anything",28,"#888888")
    elif t>=16.94:
        codex.text(draw,56,293,"Use",28)
        panel.paste(codex.CHIP,(102,288))
        codex.text(draw,205,293,codex.typed(PROMPT,t,16.96,17.47),28)
    else:
        codex.text(draw,56,293,codex.typed("Use @iZop",t,16.22,16.59),28)
        if t>=16.61:
            draw.rounded_rectangle((52,180,392,252),18,fill="#252525",outline="#545454")
            panel.paste(codex.CHIP,(68,198))
            codex.text(draw,184,202,"Add to chat",26)

    if t>=codex.SENT:
        x,y=875,412
    elif t>=16.94:
        x,y=codex.interpolate((175,214),(882,413),(t-17.03)/.49)
    else:
        x,y=codex.interpolate((356,297),(175,216),(t-16.62)/.30)
    codex.pointer(draw,x,y,17.52 if t>=17.38 else 16.94,t)
    return panel

def make_reel_card():
    with av.open(str(reel.MASTER)) as source:
        frame=next(frame for frame in source.decode(video=0) if frame.time>=4.90).to_image()
    photo=ImageOps.fit(frame,(218,390),Image.Resampling.LANCZOS).convert("RGBA")
    mask=Image.new("L",photo.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,217,389),24,fill=255)
    photo.putalpha(mask)
    return np.asarray(photo)


VIDEO_CARD = make_reel_card()


def reel_thumbnail(time,scale):
    base=VIDEO_CARD.copy()
    height,width=base.shape[:2]
    y,x=np.mgrid[0:height,0:width].astype(np.float32)
    slope=x/width + y/height*.77
    gleam=np.exp(-((slope-(.38+.27*np.sin(time*1.10)))/.15)**2)
    level=(.17*gleam*(1-.66*y/height))[:, :, None]
    color=np.array([222,235,247],dtype=np.float32)
    base[:,:, :3] = np.clip(base[:,:, :3]*(1-level)+color*level,0,255)
    card=Image.fromarray(base)
    ink=Image.new("RGBA",card.size)
    draw=ImageDraw.Draw(ink)
    draw.polygon([(102,182),(102,208),(123,195)],fill=(255,255,255,236))
    card.alpha_composite(ink)
    return card.resize((round(width*scale),round(height*scale)),Image.Resampling.LANCZOS)


def path_point(start,control,end,t):
    return tuple(round((1-t)**2*a+2*(1-t)*t*b+t*t*c)
                 for a,b,c in zip(start,control,end))

def distribute(frame,t):
    elapsed=t-DISTRIBUTE
    envelope=min(reel.ease(elapsed/.18),reel.ease((END-t)/.19))
    frame[:]=np.round(frame*(1-.58*envelope)).astype(np.uint8)
    layer=Image.new("RGBA",(1080,905))
    draw=ImageDraw.Draw(layer)
    top=487
    origin=(523,864-top)
    cards=[]
    for index,dest in enumerate(DESTINATIONS):
        x,y=dest.position
        target=(x,y-top)
        is_lower=index==len(DESTINATIONS)-1
        start=(origin[0],origin[1]+108) if is_lower else origin
        bend=(start[0] if is_lower else (start[0]+x)//2, target[1]+25)
        lag=.10+index*.065
        flow=reel.ease((elapsed-lag)/.43)
        appear=reel.ease((elapsed-lag-.27)/.24)
        if flow>0:
            points=[path_point(start,bend,target,step*flow/20) for step in range(21)]
            draw.line(points,fill=(211,227,239,92),width=2,joint="curve")
            if flow<1:
                px,py=points[-1]
                draw.ellipse((px-6,py-6,px+6,py+6),fill=(232,245,255,221))
        if appear>0:
            cards.append((dest,x,target[1],appear,elapsed-lag))
    scale=.84+.16*reel.ease(elapsed/.33)
    center=reel_thumbnail(elapsed,scale)
    layer.alpha_composite(center,(origin[0]-center.width//2,origin[1]-center.height//2))
    layer.putalpha(layer.getchannel("A").point(lambda alpha: round(alpha*envelope)))
    reel.composite(frame,np.asarray(layer),0,top)
    for dest,x,y,appear,time in cards:
        floating_logo(frame,dest,x,y+top,appear,time,envelope)


def demo(frame,t):
    if t>=DISTRIBUTE:
        distribute(frame,t)
        return
    reference_time=t+CHAT_SHIFT
    if reference_time<codex.PLUGINS:
        picture=codex.home_frame(reference_time)
        width=1030
    elif reference_time<codex.DETAILS:
        picture=codex.search_frame(reference_time)
        width=992
    elif reference_time<codex.COMPOSER:
        picture=codex.install_frame(reference_time)
        width=1012
    else:
        picture=composer(reference_time)
        width=1004
    opacity=.60+.40*reel.ease((t-START)/.12)
    opacity*=1-.62*reel.ease((t-(DISTRIBUTE-.16))/.16)
    frame[:]=np.round(frame*(1-.54*opacity)).astype(np.uint8)
    height=round(picture.height*width/picture.width)
    picture=picture.resize((width,height),Image.Resampling.LANCZOS).convert("RGBA")
    picture.putalpha(round(255*opacity))
    reel.composite(frame,np.asarray(picture),(1080-width)//2,886-height//2)
