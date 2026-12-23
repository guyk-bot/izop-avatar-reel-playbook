"""Rebuild Episode 003 using a new, independently verified clean avatar master.

The instructional body must remain the same for automated retiming. A new opening
hook and CTA may have different words. Their captions are generated from the new
timings; obsolete opening motion is suppressed unless deliberately requested.
"""
import argparse
import json
import math
import re
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

import render_3d_motion_reel as archived

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = json.loads((ROOT/'captions/Caption forced alignment.json').read_text(encoding='utf-8'))
CUES = json.loads((ROOT/'audio/Caption timing revision sound cues.json').read_text(encoding='utf-8'))
REFERENCE_DURATION = 36.125
FPS = 24


def normalized(word):
    return re.sub(r'[^a-z0-9]', '', word.lower())


def sequence(word_list):
    return [normalized(word['word']) for word in word_list]


def check_words(words, duration):
    previous_end = 0
    if not words:
        raise ValueError('The new alignment is empty.')
    for word in words:
        start,end = word['start'],word['end']
        if not math.isfinite(start) or not math.isfinite(end) or start < previous_end - .001 or end <= start or end > duration+.05:
            raise ValueError(f"Invalid/overlapping timing for {word['word']}: {start}–{end}")
        previous_end = end


class Timeline:
    def __init__(self, alignment, duration):
        old = REFERENCE['words']
        new = alignment['words']
        check_words(new,duration)
        if sequence(new) != [normalized(w) for w in alignment['script'].split()]:
            raise ValueError('The alignment words differ from its approved script.')
        body = sequence(old[4:81])
        tokens = sequence(new)
        matches = [i for i in range(len(tokens)-len(body)+1) if tokens[i:i+len(body)] == body]
        if len(matches) != 1:
            raise ValueError('Find the exact instructional body in the new script, or adapt the motion plan and groups for its edited wording.')
        self.first = matches[0]
        self.last = self.first+len(body)
        if self.first < 1 or self.last >= len(new):
            raise ValueError('The new master must include a hook and a CTA.')
        self.hook = new[:self.first]
        self.cta = new[self.last:]
        self.hook_changed = sequence(self.hook) != sequence(old[:4])
        self.cta_changed = sequence(self.cta) != sequence(old[81:])
        pairs = [(0.,0.),(REFERENCE_DURATION,duration)]
        def add_words(a,b):
            for x,y in zip(a,b):
                pairs.extend([(x['start'],y['start']),(x['end'],y['end'])])
        if self.hook_changed:
            pairs.extend([(old[0]['start'],self.hook[0]['start']),(old[3]['end'],self.hook[-1]['end'])])
        else:
            add_words(old[:4],self.hook)
        add_words(old[4:81],new[self.first:self.last])
        if self.cta_changed:
            pairs.extend([(old[81]['start'],self.cta[0]['start']),(old[-1]['end'],self.cta[-1]['end'])])
        else:
            add_words(old[81:],self.cta)
        xs,ys = [],[]
        for x,y in sorted(pairs):
            if xs and x == xs[-1] and y == ys[-1]:
                continue
            if xs and (x <= xs[-1] or y < ys[-1]):
                raise ValueError('Timing anchors are out of order. Refine the measured word boundaries.')
            xs.append(x)
            ys.append(y)
        self.old,self.new = np.array(xs),np.array(ys)
        # Adjacent words can legitimately share a boundary, and a new actor
        # can start speaking on frame zero. Use the last old anchor at an
        # identical new timestamp for the inverse mapping.
        unique = np.r_[self.new[1:] != self.new[:-1], True]
        self.inverse_new = self.new[unique]
        self.inverse_old = self.old[unique]

    def old_time(self,t):
        return float(np.interp(t,self.inverse_new,self.inverse_old))

    def new_time(self,t):
        return float(np.interp(t,self.old,self.new))


def custom_caption(frame,words,t,position=760):
    """Display short word groups from the actual new hook or CTA."""
    groups = [words[i:i+3] for i in range(0,len(words),3)]
    for group in groups:
        if not group[0]['start']-.03 <= t <= group[-1]['end']+.15:
            continue
        style = []
        size = 61
        draw = ImageDraw.Draw(Image.new('L',(1,1)))
        for word in group:
            key = normalized(word['word'])
            show = word['word'].replace(',','').replace('.','')
            marked = key in archived.accents and key not in {'manage','comment'}
            style.append((word,show.upper() if marked and key not in ('claude','instagram','izop') else show,marked,key))
        while True:
            fonts = [archived.fnt(archived.BOLD if marked else archived.BODY,size) for _,_,marked,_ in style]
            widths = [draw.textlength(item[1],font=font) for item,font in zip(style,fonts)]
            if sum(widths)+10*(len(widths)-1) <= 608 or size <= 18:
                break
            size -= 2
        x = (archived.W-sum(widths)-10*(len(widths)-1))/2
        for (word,show,marked,key),font,width in zip(style,fonts,widths):
            if t >= word['start']-.035:
                overlay = archived.caption_word(show,marked,key,font,width,115,x,80)
                archived.overlay(frame,np.asarray(overlay),archived.W/2,position+57.5,archived.smooth((t-word['start']+.035)/.07))
            x += width+10
        return


def render_frame(bgr,t,timeline,keep_hook_motion):
    old_t = timeline.old_time(t)
    replace_hook = timeline.hook_changed and old_t < REFERENCE['words'][4]['start']-.035
    replace_cta = timeline.cta_changed and old_t >= REFERENCE['words'][81]['start']-.035
    frame = archived.compose(bgr,old_t,show_caption=not (replace_hook or replace_cta),
                             show_hook=not timeline.hook_changed or keep_hook_motion)
    if replace_hook:
        custom_caption(frame,timeline.hook,t,958 if keep_hook_motion else 761)
    if replace_cta:
        custom_caption(frame,timeline.cta,t,958)
    return frame


def map_cues(timeline,keep_hook_motion):
    new_cues = []
    for cue in CUES['cues']:
        if timeline.hook_changed and not keep_hook_motion and cue['action'] in (
            'Claude appears','Instagram flies in','Claude to Instagram connection'
        ):
            continue
        updated = {**cue,'time':round(timeline.new_time(cue['time']),3)}
        new_cues.append(updated)
    return {**CUES,'cues':new_cues}


def mix(source,duration,cues,out):
    sr = 48000
    count = round(duration*sr)
    voice = archived.decode(source)
    mixed = np.zeros((count,2),np.float32)
    mixed[:min(count,len(voice))] = voice[:count]
    offset = round(cues['musicOffset']*sr)
    music = archived.decode(archived.LIBRARY/cues['music'])
    if len(music)-offset < count:
        raise ValueError('The music bed is too short for this master. Choose an approved edit to its loop or bed.')
    bed = music[offset:offset+count].copy()
    bed *= 10**(-30/20)/max(float(np.sqrt(np.mean(bed**2))),1e-6)
    for duration_seconds,window in [(0.30,'in'),(0.65,'out')]:
        n = min(count,round(duration_seconds*sr))
        if window == 'in':
            bed[:n] *= np.linspace(0,1,n)[:,None]
        else:
            bed[-n:] *= np.linspace(1,0,n)[:,None]
    mixed += bed
    for cue in cues['cues']:
        sound = archived.decode(archived.LIBRARY/cue['file'])
        a = round(cue['offset']*sr)
        b = round((cue['offset']+cue['duration'])*sr)
        sample = sound[a:b].copy()
        if not len(sample):
            raise ValueError(f"Missing audio excerpt for {cue['action']}")
        sample *= cue['peak']/max(float(np.max(np.abs(sample))),1e-6)
        head,tail = min(480,len(sample)//2),min(2160,len(sample)//2)
        if head: sample[:head] *= np.linspace(0,1,head)[:,None]
        if tail: sample[-tail:] *= np.linspace(1,0,tail)[:,None]
        position = round(cue['time']*sr)
        length = min(len(sample),count-position)
        if length < len(sample):
            print(f"Review tail at the end: {cue['action']} ({len(sample)-max(0,length)} samples truncated)")
        if length > 0:
            mixed[position:position+length] += sample[:length]
    peak = float(np.max(np.abs(mixed)))
    if peak>.97:
        mixed *= .97/peak
    subprocess.run([archived.FF,'-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-',
                    '-c:a','pcm_s16le',str(out)],input=mixed.tobytes(),check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True,type=Path,help='New avatar-only clean master at 24 fps, no overlays or music')
    parser.add_argument('--alignment',required=True,type=Path,help='Verified word timing JSON from the actual new master')
    parser.add_argument('--output-dir',required=True,type=Path,help='New project output folder')
    parser.add_argument('--preview',action='store_true',help='Render a contact sheet only, before committing to the complete edit')
    parser.add_argument('--keep-hook-motion',action='store_true',help='Only if changed hook still calls for Claude/Instagram icons; inspect the new icon timings')
    args = parser.parse_args()
    source = args.source.resolve()
    cap = cv2.VideoCapture(str(source))
    count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not cap.isOpened() or not count or abs(fps-FPS)>.01:
        raise ValueError('Provide the verified 24 fps clean master with picture and dialogue.')
    duration = count/fps
    alignment = json.loads(args.alignment.read_text(encoding='utf-8'))
    timeline = Timeline(alignment,duration)
    for font in (archived.BOLD,archived.BODY):
        if not font.is_file():
            raise FileNotFoundError(f'Missing caption font {font}. See render/README.md.')
    out = args.output_dir.resolve()
    out.mkdir(parents=True,exist_ok=True)
    cues = map_cues(timeline,args.keep_hook_motion)
    (out/'retimed-sound-cues.json').write_text(json.dumps(cues,indent=2)+'\n',encoding='utf-8')
    if args.preview:
        sheet = Image.new('RGB',(1350,1140),(18,18,21))
        draw = ImageDraw.Draw(sheet)
        for j,old_t in enumerate([.4,2.1,3.95,5.47,6.9,8.25,10.12,12.8,14.6,16.2,18.85,20.9,24.35,26.18,27.96,31.9,34.04,35.5]):
            t = timeline.new_time(old_t)
            cap.set(cv2.CAP_PROP_POS_MSEC,t*1000)
            ok,bgr = cap.read()
            if ok:
                image = Image.fromarray(cv2.cvtColor(render_frame(bgr,t,timeline,args.keep_hook_motion),cv2.COLOR_BGR2RGB))
                image.thumbnail((215,350))
                x,y = j%6*225+(225-image.width)//2,j//6*380
                sheet.paste(image,(x,y))
                draw.text((x,y+351),f'{t:.2f}s',fill='white')
        sheet.save(out/'preview.jpg',quality=92)
        cap.release()
        return
    picture = out/'picture.mp4'
    proc = subprocess.Popen([archived.FF,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280',
                             '-r','24','-i','-','-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p',str(picture)],stdin=subprocess.PIPE)
    index = 0
    try:
        while True:
            ok,frame = cap.read()
            if not ok: break
            proc.stdin.write(render_frame(frame,index/FPS,timeline,args.keep_hook_motion).tobytes())
            index += 1
    finally:
        cap.release()
        proc.stdin.close()
    if proc.wait() or index != count:
        raise RuntimeError('Video frame encode/read did not complete.')
    wav = out/'mix.wav'
    mix(source,index/FPS,cues,wav)
    final = out/'pre-upscale.mp4'
    subprocess.run([archived.FF,'-v','error','-y','-i',str(picture),'-i',str(wav),'-map','0:v:0','-map','1:a:0',
                    '-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',str(final)],check=True)
    print(f'Rendered {final} ({duration:.2f}s). Review this before ordering iZop 1080p upscale.')


if __name__ == '__main__':
    main()
