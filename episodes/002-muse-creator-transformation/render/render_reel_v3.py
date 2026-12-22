from pathlib import Path
import subprocess, wave, json, math
import cv2
import numpy as np
from PIL import Image, ImageDraw
import render_reel_v2 as previous

from paths import VIDEO, STUDIO
FF=previous.FF
W,P,FPS=previous.W,previous.P,previous.FPS
SCREEN=cv2.imread(str(STUDIO/'studio-clean-start.png'))
assert SCREEN is not None
source=cv2.VideoCapture(str(VIDEO/'orbit-green-screen.mp4'))
raw=[]
while True:
    ok,frame=source.read()
    if not ok:break
    raw.append(frame)
source.release()
assert len(raw)==96
FH,FW=raw[0].shape[:2]

def ordered_quad(points):
    p=np.array(points,dtype=np.float32)
    sums=p.sum(axis=1); differences=p[:,1]-p[:,0]
    return np.array([p[sums.argmin()],p[differences.argmin()],p[sums.argmax()],p[differences.argmax()]],dtype=np.float32)

def intersection(p1,p2,p3,p4):
    a=p2-p1;b=p4-p3;cross=a[0]*b[1]-a[1]*b[0]
    if abs(cross)<1e-4:return p2
    d=p3-p1;t=(d[0]*b[1]-d[1]*b[0])/cross
    return p1+t*a

def find_screen(frame):
    b,g,r=cv2.split(frame.astype(np.int16))
    score=g-np.maximum(b,r)
    strong=((score>40)&(g>85)).astype(np.uint8)*255
    strong=cv2.morphologyEx(strong,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    contours,_=cv2.findContours(strong,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    if not contours:return None,None
    contour=max(contours,key=cv2.contourArea)
    if cv2.contourArea(contour)<450:return None,None
    hull=cv2.convexHull(contour); perimeter=cv2.arcLength(hull,True)
    poly=cv2.approxPolyDP(hull,.005*perimeter,True).reshape(-1,2).astype(np.float32)
    q=None
    for epsilon in [.009,.012,.015,.019,.024,.03,.04,.055,.07]:
        approx=cv2.approxPolyDP(hull,epsilon*perimeter,True)
        if len(approx)==4:q=ordered_quad(approx.reshape(4,2));break
    if q is None:q=ordered_quad(cv2.boxPoints(cv2.minAreaRect(contour)))
    tl,tr,br,bl=q
    # Extrapolate the unseen part of the panel as it enters from the right.
    if tr[0]>=FW-4 and br[0]>=FW-4:
        height=np.linalg.norm(bl-tl)
        target=max(height*1.60, np.linalg.norm(tr-tl))
        top_vec=tr-tl;bottom_vec=br-bl
        tr=tl+top_vec*target/max(1,np.linalg.norm(top_vec))
        br=bl+bottom_vec*target/max(1,np.linalg.norm(bottom_vec))
        q=np.array([tl,tr,br,bl],dtype=np.float32)
    # If the top-right corner is clipped by the top of the moving frame,
    # intersect the two real display-edge lines outside the visible frame.
    upper=poly[poly[:,1]<10]
    if len(upper)>1:
        a=upper[np.argmin(upper[:,0])];b=upper[np.argmax(upper[:,0])]
        if np.linalg.norm(a-b)>12 and tr[1]<10:
            fixed=intersection(tl,a,b,br)
            if -250<fixed[1]<25 and fixed[0]<FW+100:q[1]=fixed
    # Keep the real screen matte and leave the black bezel and notch intact.
    component=np.zeros_like(strong)
    cv2.drawContours(component,[contour],-1,255,cv2.FILLED)
    component=cv2.dilate(component,np.ones((7,7),np.uint8))
    alpha=np.clip((score.astype(np.float32)-14)/55,0,1)*(component.astype(np.float32)/255)
    alpha=cv2.GaussianBlur(alpha,(3,3),.6)
    return q,alpha

keyed=[];quads=[]
sh,sw=SCREEN.shape[:2]
screen_corners=np.float32([[0,0],[sw-1,0],[sw-1,sh-1],[0,sh-1]])
for i,frame in enumerate(raw):
    q,alpha=find_screen(frame)
    quads.append(q)
    if q is None:keyed.append(frame.copy());continue
    warped=cv2.warpPerspective(SCREEN,cv2.getPerspectiveTransform(screen_corners,q),(FW,FH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    # Screen motion should carry the same optical blur as the physical camera.
    if 32<=i<=39:warped=cv2.blur(warped,(7,2))
    elif 55<=i<=70:warped=cv2.GaussianBlur(warped,(5,5),1.1)
    # A subtle display luminance falloff keeps it physically integrated.
    warped=np.clip(warped.astype(np.float32)*.95+2,0,255)
    a=alpha[:,:,None]
    result=np.round(frame*(1-a)+warped*a).astype(np.uint8)
    keyed.append(result)

def sample_orbit(time):
    index=int(np.clip(round(time*FPS),0,len(keyed)-1));return keyed[index],quads[index]

def push_into_screen(frame,quad,k):
    if quad is None:return previous.panel(frame)
    k=previous.smooth(k)
    crop_width=FH*W/P
    start=quad.copy()
    start[:,0]=(start[:,0]-(FW-crop_width)/2)*W/crop_width
    start[:,1]*=P/FH
    final=np.float32([[0,0],[W-1,0],[W-1,P-1],[0,P-1]])
    dest=np.float32(start*(1-k)+final*k)
    H=cv2.getPerspectiveTransform(quad,dest)
    out=cv2.warpPerspective(frame,H,(W,P),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if k>.86:
        a=previous.smooth((k-.86)/.14);out=cv2.addWeighted(out,1-a,previous.panel(SCREEN),a,0)
    return out

# Preserve the approved master and the original transformation. The generated
# four-second orbit is speed-ramped into the "Here's how / Open iZop Studio" beat.
original_top=previous.top
def top(t):
    if t<7.60 or t>=10.95:return original_top(t)
    if t<9.48:
        start=[7.60,7.78,8.03,8.25,8.64,8.85,9.17,9.24,9.48]
        end=[0.0,.65,1.43,1.72,2.10,2.40,3.10,3.25,3.75]
        s=float(np.interp(t,start,end))
        im,quad=sample_orbit(s)
        if t>=9.22:out=push_into_screen(im,quad,(t-9.22)/.26)
        else:out=previous.panel(im)
        if t<7.72:
            a=previous.smooth((t-7.60)/.12)
            out=cv2.addWeighted(original_top(7.60),1-a,out,a,0)
        return out
    # Continue from the identical screenshot that was attached to the MacBook.
    if t<9.72:
        center=previous.interpolate((SCREEN.shape[1]/2,SCREEN.shape[0]/2,SCREEN.shape[1]),(440,730,1000),(t-9.48)/.24)
        pointer=previous.interpolate((670,405),(461,721),(t-9.48)/.24)
        return previous.crop(SCREEN,*center,pointer=pointer,click_age=t-9.68)
    center=previous.interpolate((440,730,1000),(430,780,850),(t-9.72)/.5)
    pointer=previous.interpolate((461,721),(176,785),(t-9.72)/.44)
    return previous.crop(previous.menu,*center,pointer=pointer,click_age=t-10.15)
