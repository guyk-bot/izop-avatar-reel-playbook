from pathlib import Path
import subprocess, numpy as np, cv2
import render_reel_v3 as orbit
import render_reel_v2 as previous

from paths import STUDIO as UI
def read(name):
    im=cv2.imread(str(UI/name))
    if im is None:raise RuntimeError(name)
    return im
initial=read('studio-clean-start.png')
normal_menu=read('studio-model-menu.png')
hover_menu=read('studio-model-menu-hover.png')
selected=read('studio-model-selected.png')
previous.full=read('studio-reference-images.png')
previous.full[910,450]=(255,255,255)  # Exact blank reference-panel background.
previous.filled=read('studio-prompt-filled.png')

# Replace the screen pixels on the already-approved moving MacBook shot.
orbit.SCREEN=initial
sh,sw=initial.shape[:2]
corners=np.float32([[0,0],[sw-1,0],[sw-1,sh-1],[0,sh-1]])
for i,frame in enumerate(orbit.raw):
    quad,alpha=orbit.find_screen(frame)
    if quad is None:orbit.keyed[i]=frame.copy();continue
    warped=cv2.warpPerspective(initial,cv2.getPerspectiveTransform(corners,quad),(orbit.FW,orbit.FH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if 32<=i<=39:warped=cv2.blur(warped,(7,2))
    elif 55<=i<=70:warped=cv2.GaussianBlur(warped,(5,5),1.1)
    warped=np.clip(warped.astype(np.float32)*.95+2,0,255)
    a=alpha[:,:,None];orbit.keyed[i]=np.round(frame*(1-a)+warped*a).astype(np.uint8)
    orbit.quads[i]=quad

def top(t):
    # Use the same physical orbit, timing and persona footage up to the screen entry.
    if t<9.48:return orbit.top(t)
    if t<9.72:
        center=previous.interpolate((initial.shape[1]/2,initial.shape[0]/2,initial.shape[1]),(440,730,1000),(t-9.48)/.24)
        pointer=previous.interpolate((670,405),(473,722),(t-9.48)/.24)
        return previous.crop(initial,*center,pointer=pointer,click_age=t-9.68)
    if t<10.55:
        center=previous.interpolate((440,730,1000),(430,780,850),(t-9.72)/.28)
        pointer=previous.interpolate((473,722),(175,785),(t-9.72)/.32)
        # Only the Muse row takes the real signature lavender hover color.
        weight=previous.smooth((t-9.98)/.09)
        screen=cv2.addWeighted(normal_menu,1-weight,hover_menu,weight,0)
        return previous.crop(screen,*center,pointer=pointer,click_age=t-10.17)
    if t<11.46:
        center=previous.interpolate((430,780,850),(430,730,860),(t-10.55)/.22)
        return previous.crop(selected,*center,pointer=(173,721),click_age=t-10.55)
    # Reuse the already-synchronized attachment and typing animation, using
    # the exact same UI layout with garment-only and room-only thumbnails.
    return orbit.original_top(t)
previous.top=top
