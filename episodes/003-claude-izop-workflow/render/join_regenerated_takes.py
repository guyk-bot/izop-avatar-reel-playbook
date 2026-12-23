from pathlib import Path
import json, re, subprocess, math
import imageio_ffmpeg, cv2

root=Path(__file__).resolve().parents[1]
p=root/'video'
ff=imageio_ffmpeg.get_ffmpeg_exe()
rate=1.07
fps=24

def frame(t):
    return round(t*fps)/fps

def pause_intervals(path):
    result=subprocess.run([ff,'-hide_banner','-i',str(path),'-vn','-af','silencedetect=noise=-37dB:duration=0.27','-f','null','-'],capture_output=True,text=True,check=True)
    gaps=[]; start=None
    for line in result.stderr.splitlines():
        match=re.search(r'silence_start: ([\d.]+)',line)
        if match:start=float(match.group(1))
        match=re.search(r'silence_end: ([\d.]+)',line)
        if match and start is not None:
            gaps.append((start,float(match.group(1))));start=None
    return gaps

def trim_take(i):
    source=p/f'HappyWan Regenerated - Take {i}.mp4'
    out=p/f'HappyWan Tightened - Take {i}.mp4'
    cap=cv2.VideoCapture(str(source)); duration=cap.get(cv2.CAP_PROP_FRAME_COUNT)/cap.get(cv2.CAP_PROP_FPS);cap.release()
    gaps=pause_intervals(source)
    start=frame(max(0,gaps[0][1]-.13)) if gaps and gaps[0][0]<.01 else 0
    end=frame(min(duration,gaps[-1][0]+.24)) if gaps and gaps[-1][1]>=duration-.05 else frame(duration)
    cursor=start;kept=[]
    for a,b in gaps:
        if a<=start or b>=end or b-a<.38:continue
        left,right=frame(a+.10),frame(b-.10)
        if left>cursor and right-left>=.08:
            kept.append((cursor,left));cursor=right
    kept.append((cursor,end))
    filters=[]
    for j,(a,b) in enumerate(kept):
        filters += [f'[0:v]trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{rate}[v{j}]',f'[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,atempo={rate}[a{j}]']
    streams=''.join(f'[v{j}][a{j}]' for j in range(len(kept)))
    filters += [f'{streams}concat=n={len(kept)}:v=1:a=1[v][speech]', '[speech]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,asetpts=N/SR/TB[a]']
    subprocess.run([ff,'-v','error','-y','-i',str(source),'-filter_complex',';'.join(filters),'-map','[v]','-map','[a]','-r','24','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out)],check=True)
    return dict(file=out.name,retained=kept,rate=rate,estimated_duration=sum(b-a for a,b in kept)/rate)

maps=[trim_take(i) for i in (1,2)]
# Keep the clean avatar-only edit separately for voice and identity review.
concat_file=p/'Regenerated take order.txt'
concat_file.write_text("\n".join(f"file '{take['file']}'" for take in maps),encoding='utf8')
master=p/'HappyWan - Complete Avatar Preview.mp4'
subprocess.run([ff,'-v','error','-y','-f','concat','-safe','0','-i',str(concat_file),'-c:v','libx264','-crf','17','-preset','fast','-af','aresample=48000:async=1:first_pts=0,asetpts=N/SR/TB','-c:a','aac','-b:a','192k','-movflags','+faststart',str(master)],check=True)
(p/'Regenerated trim map.json').write_text(json.dumps(maps,indent=2),encoding='utf8')
print(json.dumps(maps))
