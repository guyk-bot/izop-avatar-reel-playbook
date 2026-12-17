"""Animate the user's redacted Codex screenshots in the iZop walkthrough."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from finish_multicam_reel import composite, ease, font

START,END=13.60,18.24
PLUGINS,DETAILS,COMPOSER,SENT=14.04,15.08,16.16,17.56
WHITE="#f5f5f5"
BACK="#181818"
from project_paths import CASE
PLATES = CASE / "references/codex"

def mask(image, box, sample):
    ImageDraw.Draw(image).rectangle(box,fill=image.getpixel(sample))

def plate(name):
    with Image.open(PLATES / (name+".png")) as im:
        return im.convert("RGB")


HOME, PLUGIN, SEARCH_RESULT, DETAIL, CHAT, CHIP = map(
    plate, ("home", "plugin", "search_result", "detail", "chat", "chip")
)


def text(draw, x,y, word,size=30,color=WHITE,anchor="lt"):
    draw.text((x,y),word, font=font("segoeui",size), fill=color,anchor=anchor)

def typed(line, t, start, end):
    return line[:max(0,min(len(line),int((len(line)+1)*(t-start)/(end-start))))]

def pointer(draw,x,y,click,t):
    if click is not None and 0<=t-click<=.18:
        r=round(10+(t-click)*85)
        draw.ellipse((x-r,y-r,x+r,y+r),outline="#d7d7da",width=2)
    draw.polygon([(x,y),(x+3,y+29),(x+10,y+22),(x+18,y+32),
                  (x+24,y+27),(x+17,y+17),(x+29,y+16)],
                 fill="#fafafa",outline="#101013",width=2)

def interpolate(a,b,p):
    return tuple(round(x+(y-x)*ease(p)) for x,y in zip(a,b))

def home_frame(t):
    panel=HOME.copy()
    draw=ImageDraw.Draw(panel)
    x,y=interpolate((351,308),(124,390),(t-START)/.36)
    pointer(draw,x,y,13.96,t)
    return panel

def search_frame(t):
    panel=PLUGIN.copy()
    draw=ImageDraw.Draw(panel)
    if t>=14.20:
        mask(panel,(105,181,800,224),(412,206))
    query=typed("iZop",t,14.24,14.65)
    if query:
        text(draw,111,192,query,27)
        if t<14.65:
            x=112+font("segoeui",27).getlength(query)
            draw.line((x,190,x,219),fill=WHITE,width=2)
    if query=="iZop":
        panel.paste(SEARCH_RESULT,(21,294))
    x,y=interpolate((92,186),(178,345),(t-14.64)/.36)
    pointer(draw,x,y,15.00 if t>=14.64 else 14.20,t)
    return panel

def install_frame(t):
    panel=DETAIL.copy()
    draw=ImageDraw.Draw(panel)
    installed=t>=15.76
    button=(311,262,477,318)
    draw.rounded_rectangle(button,20,fill="#252525" if installed else "#f1f1f1")
    text(draw,394,290,"Installed" if installed else "Install",28,
         WHITE if installed else "#242424","mm")
    x,y=interpolate((246,234),(399,293),(t-DETAILS)/.52)
    pointer(draw,x,y,15.60,t)
    return panel

def composer_frame(t):
    panel=Image.new("RGB",(983,514),BACK)
    panel.paste(CHAT,(18,170))
    draw=ImageDraw.Draw(panel)
    sent=t>=SENT
    suffix=typed(" and edit this video",t,16.94,17.42)
    if sent:
        draw.rounded_rectangle((363,56,922,139),26,fill="#343434")
        text(draw,392,80,"Use",30)
        panel.paste(CHIP,(450,76))
        text(draw,553,80,"and edit this video",30)
        text(draw,56,295,"Do anything",28,"#888888")
    elif t>=16.94:
        text(draw,56,295,"Use",28)
        panel.paste(CHIP,(100,290))
        text(draw,205,295,suffix.lstrip(),28)
    else:
        text(draw,56,295,typed("Use @iZop",t,16.23,16.62),28)
        if t>=16.61:
            draw.rounded_rectangle((54,158,379,230),17,fill="#252525",outline="#5a5a5a")
            # Reuse the tagged iZop chip from the real composer.
            panel.paste(CHIP,(69,176))
            text(draw,181,181,"Add to chat",26)
    if t>=17.56:
        x,y=875,412
    elif t>=16.94:
        x,y=interpolate((175,196),(883,414),(t-17.03)/.48)
    else:
        x,y=interpolate((359,293),(175,196),(t-16.62)/.30)
    pointer(draw,x,y,17.52 if t>=17.38 else 16.94,t)
    return panel

def demo(frame,t):
    if t<PLUGINS:
        picture=home_frame(t)
        width=1030
    elif t<DETAILS:
        picture=search_frame(t)
        width=992
    elif t<COMPOSER:
        picture=install_frame(t)
        width=1012
    else:
        picture=composer_frame(t)
        width=1004
    opacity=min(ease((t-START)/.10), ease((END-t)/.12))
    frame[:]=np.round(frame*(1-.54*opacity)).astype(np.uint8)
    height=round(picture.height*width/picture.width)
    picture=picture.resize((width,height),Image.Resampling.LANCZOS).convert("RGBA")
    picture.putalpha(round(opacity*255))
    composite(frame,np.asarray(picture),(1080-width)//2,886-height//2)
