from pathlib import Path
import json, subprocess, re
import cv2, imageio_ffmpeg
from verify_regenerated_takes import check

ROOT=Path(__file__).resolve().parents[1]
VIDEO=ROOT/'video'
FF=imageio_ffmpeg.get_ffmpeg_exe()
PREVIOUS=VIDEO/'HappyWan - Complete Avatar Preview.mp4'
CTA=VIDEO/'HappyWan Regenerated - Updated CTA.mp4'
NEW=VIDEO/'HappyWan - Complete Avatar Preview (Updated CTA).mp4'
LINE="Comment iZop, and I'll send you the link."

def frame(t):return round(t*24)/24
def duration(path):
    cap=cv2.VideoCapture(str(path))
    d=cap.get(cv2.CAP_PROP_FRAME_COUNT)/cap.get(cv2.CAP_PROP_FPS)
    cap.release();return d

def detect_silence(path):
    result=subprocess.run([FF,'-hide_banner','-i',str(path),'-vn','-af','silencedetect=noise=-37dB:duration=0.25','-f','null','-'],capture_output=True,text=True,check=True)
    gaps=[];start=None
    for line in result.stderr.splitlines():
        m=re.search(r'silence_start: ([\d.]+)',line)
        if m:start=float(m.group(1))
        m=re.search(r'silence_end: ([\d.]+)',line)
        if m and start is not None:gaps.append((start,float(m.group(1))));start=None
    return gaps

if __name__=='__main__':
    review=check(CTA,LINE)
    print('CTA silence intervals:',detect_silence(CTA))
    d=duration(CTA);gaps=detect_silence(CTA)
    start=frame(max(0,gaps[0][1]-.13)) if gaps and gaps[0][0]<.02 else 0
    end=frame(min(d,gaps[-1][0]+.27)) if gaps and gaps[-1][1]>=d-.05 else frame(d)
    # The previous master has a visual edit at 32.958 seconds immediately
    # after "socials", before the superseded CTA.
    cut=791/24
    filters=(f'[0:v]trim=end={cut},setpts=PTS-STARTPTS[v0];'
             f'[0:a]atrim=end={cut},asetpts=PTS-STARTPTS[a0];'
             f'[1:v]trim=start={start}:end={end},setpts=PTS-STARTPTS[v1];'
             f'[1:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS,'
             'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,asetpts=N/SR/TB[a1];'
             '[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][aout];'
             '[aout]aresample=48000,asetpts=N/SR/TB[a]')
    subprocess.run([FF,'-v','error','-y','-i',str(PREVIOUS),'-i',str(CTA),'-filter_complex',filters,'-map','[v]','-map','[a]','-r','24','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(NEW)],check=True)
    prior=json.loads(PREVIOUS.with_suffix('.transcript.json').read_text(encoding='utf8'))
    updated=prior['expected'].split('Comment AI,')[0]+LINE
    print('Final script words:',len(updated.split()))
    check(NEW,updated)
