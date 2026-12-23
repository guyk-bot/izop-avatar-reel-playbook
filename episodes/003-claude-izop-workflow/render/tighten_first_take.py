from pathlib import Path
import json,math,subprocess,re
import imageio_ffmpeg
root=Path(__file__).resolve().parents[1]
source=root/'video/HappyWan - 480p Master.mp4'
ff=imageio_ffmpeg.get_ffmpeg_exe()
max_end=36.375
rate=1.11
r=subprocess.run([ff,'-hide_banner','-i',str(source),'-vn','-af','silencedetect=noise=-37dB:duration=0.25','-f','null','-'],capture_output=True,text=True,check=True)
gaps=[]
start=None
for line in r.stderr.splitlines():
    m=re.search(r'silence_start: ([\d.]+)',line)
    if m:start=float(m.group(1))
    m=re.search(r'silence_end: ([\d.]+)',line)
    if m and start is not None:gaps.append((start,float(m.group(1))));start=None
def frame(seconds):return round(seconds*24)/24
cursor=frame(.26);kept=[]
for a,b in gaps:
    if a<=0 or a>=max_end or b>max_end or b-a<.32:continue
    left=frame(a+.08);right=frame(b-.08)
    if left>cursor and right-left>.10:
        kept.append((cursor,left))
        cursor=right
kept.append((cursor,frame(max_end)))
filterparts=[]
for idx,(a,b) in enumerate(kept):
    filterparts.extend([f'[0:v]trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{rate}[v{idx}]',f'[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,atempo={rate}[a{idx}]'])
joined=''.join(f'[v{i}][a{i}]' for i in range(len(kept)))
filterparts.append(f'{joined}concat=n={len(kept)}:v=1:a=1[v][a]')
dst=root/'video/HappyWan - Tightened First Take.mp4'
if not dst.exists():
    subprocess.run([ff,'-v','error','-i',str(source),'-filter_complex',';'.join(filterparts),'-map','[v]','-map','[a]','-r','24','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-n',str(dst)],check=True)
(root/'video/First take trim map.json').write_text(json.dumps(dict(source=source.name,retainedIntervals=kept,rate=rate,output=dst.name),indent=2),encoding='utf-8')
print(f'Original retained intervals {len(kept)}, estimated result {sum(b-a for a,b in kept)/rate:.2f}s')
