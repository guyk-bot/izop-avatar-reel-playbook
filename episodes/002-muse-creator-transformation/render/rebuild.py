from pathlib import Path
import json
import subprocess
import wave
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import render_reel_v7 as reel
import render_reel_v5 as ui
import render_reel_v2 as source
from paths import BUILD, MUSIC, EPISODE


WORK = BUILD
FINAL = BUILD / 'rebuilt-final.mp4'
LIBRARY = MUSIC / 'Sound effects'
SR = 48000
PROMPT = 'Use @1 face, @2 outfit, @3 room.'
START_TYPING = 17.24
END_TYPING = 18.44
FONT = ImageFont.truetype(str(reel.LATO.with_name('Lato-Regular.ttf')), 22)
blank = ui.full[425:558, 70:499].copy()
blank[:, :12] = blank[:, 14:26]
rng = np.random.default_rng(64)
intervals = rng.uniform(.7, 1.35, len(PROMPT))
for i, char in enumerate(PROMPT):
    if char == ' ':
        intervals[i] *= 1.25
key_times = START_TYPING + np.cumsum(intervals) / intervals.sum() * (END_TYPING - START_TYPING)


def prompt_pixels(t):
    count = int(np.searchsorted(key_times, t, side='right'))
    im = ui.filled.copy()
    im[425:558, 70:499] = blank
    patch = Image.fromarray(cv2.cvtColor(im[425:558, 70:499], cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(patch)
    content = PROMPT[:count]
    draw.text((4, 9), content, font=FONT, fill=(24, 24, 31))
    if count < len(PROMPT) or t < END_TYPING + .07:
        x = 4 + draw.textlength(content, font=FONT)
        draw.line((x, 7, x, 33), fill=(36, 35, 42), width=1)
    im[425:558, 70:499] = cv2.cvtColor(np.asarray(patch), cv2.COLOR_RGB2BGR)
    return im


ui.prompt_pixels = prompt_pixels
ui.filled[425:558, 70:499] = prompt_pixels(19)[425:558, 70:499]


def decode(path, start=0, duration=None, af=None):
    cmd = [source.FF, '-hide_banner', '-loglevel', 'error', '-ss', str(start), '-i', str(path), '-vn']
    if duration is not None:
        cmd += ['-t', str(duration)]
    if af:
        cmd += ['-af', af]
    cmd += ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.check_output(cmd), np.float32).reshape(-1, 2).copy()


def mix_audio():
    count = round(source.DURATION * SR)
    speech = decode(source.VIDEO / 'master.mp4', 0, source.END, 'highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=7')
    speech = np.concatenate((speech[:round(source.CUT_A * SR)], speech[round(source.CUT_B * SR):round(source.END * SR)]))
    speech = np.pad(speech[:count], ((0, max(0, count - len(speech))), (0, 0)))
    cut = round(source.CUT_A * SR)
    fade = round(.012 * SR)
    speech[cut-fade:cut] *= np.linspace(1, 0, fade)[:, None]
    speech[cut:cut+fade] *= np.linspace(0, 1, fade)[:, None]
    music_path = source.MUSIC / 'Music' / "ES_A Journalist's Dream - Out To The World.mp3"
    music = decode(music_path, 8, source.DURATION, 'highpass=f=55,loudnorm=I=-29:TP=-4:LRA=8')
    music = np.pad(music[:count], ((0, max(0, count - len(music))), (0, 0)))
    music[:round(.22*SR)] *= np.linspace(0, 1, round(.22*SR))[:,None]
    music[-round(.65*SR):] *= np.linspace(1, 0, round(.65*SR))[:,None]
    mix = speech + music * .75
    cues = []
    bank = {}

    def add(time, folder, name, onset, length, peak, action, speed=1, balance=0):
        path = LIBRARY / folder / ('ES_' + name + ' - Epidemic Sound.mp3')
        if path not in bank:
            bank[path] = decode(path)
        sample = bank[path][round(onset*SR):round((onset+length)*SR)].copy()
        if speed != 1:
            at = np.arange(0, len(sample)-1, speed)
            sample = np.column_stack([np.interp(at, np.arange(len(sample)), sample[:, i]) for i in range(2)])
        sample *= peak / max(.001, float(np.max(np.abs(sample))))
        release = min(round(.035*SR), len(sample)//4)
        sample[-release:] *= np.linspace(1, 0, release)[:,None]
        sample[:, 0] *= 1 - max(0, balance)
        sample[:, 1] *= 1 + min(0, balance)
        final_time = time if time < source.CUT_A else time - source.DELTA
        a = round(final_time * SR)
        b = min(count, a + len(sample))
        mix[a:b] += sample[:b-a]
        cues.append(dict(action=action, time=round(final_time, 4), sourceTime=round(time, 4), file=path.relative_to(EPISODE).as_posix(), fileOffset=onset, duration=round((b-a)/SR, 4), peakGain=peak, speed=speed))

    clicks = 'Click Tap Pop'
    whooshes = 'Whoosh Swoosh'
    library = 'Sound library'
    team = 'iZop Team'
    # Consecutive transformation beats use distinct tonal and physical textures.
    add(1.16, clicks, 'User Interface, Click, Button Press Click, Tap, Video Game, Main Menu, Select, Positive 03', 0, .40, .19, 'First Fixed')
    add(2.87, whooshes, 'Swooshes, Whoosh, Short, Mid Freq, Tonal', .28, .63, .15, 'Outfit transition')
    add(3.02, library, 'User Interface, Alert, Buff, Achievement, Item Pick Up, Positive, Video Game', .15, 1.02, .13, 'Upgraded')
    add(4.51, library, 'Scifi, Mechanism, Cybertech, Transformation Activation 01', .09, .79, .15, 'Second Fixed, lighting switch')
    add(5.99, 'Risers', 'Designed, Riser, Transition, Fast, Short, Clean 01', 3.45, .75, .09, 'Better set transition')
    add(6.27, library, 'Games, Video, Jump, Video Game Character, Meme Redesign', 0, .67, .13, 'Mascot jump')
    add(6.43, library, 'User Interface, Misc, Completions, Digital, Achievement', 0, .94, .17, 'Done')
    add(6.88, clicks, 'Cartoon, Pop, Small Lid', .025, .24, .10, 'Mascot settles')
    add(7.59, whooshes, 'Swooshes, Whoosh, Designed, Generic, Air', .07, .45, .17, 'Camera orbit')
    add(8.56, whooshes, 'Swooshes, Whoosh, Short, Mid Freq, Dry 02', .26, .68, .14, 'Push into MacBook')
    mouse = 'Computers, Keyboard & Mouse, Mouse, Wireless, Small, Clicks, Multiple'
    add(9.76, clicks, mouse, .17, .34, .16, 'Open model menu')
    add(10.19, clicks, mouse, .70, .24, .15, 'Select Muse Video 2')
    add(10.25, clicks, 'User Interface, Click, Sci Fi Games, UI Menu, Very Short, Open 16', .07, .40, .10, 'Model selected')
    add(11.89, clicks, mouse, 1.49, .26, .16, 'Click upload photo')
    add(12.00, clicks, 'User Interface, Click, Sci Fi Games, UI Menu, Very Short, Open 11', 0, .45, .14, 'Photo appears')
    add(12.83, clicks, mouse, .17, .23, .15, 'Click upload outfit')
    add(13.00, clicks, 'User Interface, Click, Button Press Click, Tap, Video Game, Main Menu, Select, Positive 05', 0, .42, .15, 'Outfit appears')
    add(14.05, clicks, mouse, 2.81, .28, .16, 'Click upload location')
    add(14.18, library, 'User Interface, Click, UI Buttons, Confirm, Light', 0, .67, .13, 'Location appears')
    add(14.63, whooshes, 'Swooshes, Whoosh, Short, High Freq, Dry', .24, .35, .075, 'Scroll to prompt')
    add(17.22, clicks, mouse, .70, .18, .14, 'Focus prompt')
    # The downloaded laptop spacebar recording supplies varied, natural key attacks.
    key = 'Computers, Keyboard & Mouse, Keyboard, Laptop, Notebook, Spacebar Press'
    for i, when in enumerate(key_times):
        if i % 2 == 1 or PROMPT[i] == ' ':
            space = PROMPT[i] == ' '
            add(float(when), clicks, key, .004, .12, float(rng.uniform(.105,.16) if space else rng.uniform(.073,.13)), 'Typing: space' if space else 'Typing: key', float(rng.uniform(.88,1.03) if space else rng.uniform(1.05,1.34)), float(rng.uniform(-.12,.12)))
    add(18.57, whooshes, 'Swooshes, Whoosh, Short, Mid Freq, Dry 01', .15, .48, .075, 'Scroll to Generate')
    add(19.55, clicks, mouse, 1.49, .25, .19, 'Press Generate')
    add(19.64, team, 'User Interface, Alert, Tonal, Digital Button Confirm', 0, 1.15, .16, 'Button bounce and highlight')
    add(20.09, whooshes, 'Swooshes, Whoosh, Designed, Generic, Air', .08, .45, .12, 'Return to avatar')
    add(21.29, team, 'Games, Video, Positive, Shimmer, Bright', 0, 1.91, .125, 'Comment MUSE and farewell')
    peak = float(np.max(np.abs(mix)))
    if peak > .84:
        mix *= .84 / peak
    out = WORK / 'final-mix.wav'
    with wave.open(str(out), 'wb') as handle:
        handle.setnchannels(2)
        handle.setsampwidth(2)
        handle.setframerate(SR)
        handle.writeframes(np.rint(mix*32767).astype('<i2').tobytes())
    (WORK / 'sound-cues.json').write_text(json.dumps(dict(music=music_path.relative_to(EPISODE).as_posix(), musicOffset=8, prompt=PROMPT, typingKeyTimes=[round(float(t-source.DELTA),4) for t in key_times], cues=cues), indent=2), encoding='utf-8')
    return out


def render():
    audio = mix_audio()
    cmd = [source.FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{source.W}x{source.H}', '-r', str(source.FPS), '-i', '-', '-i', str(audio), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', str(FINAL)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i in range(source.FRAMES):
            frame = reel.frame_at(i / source.FPS)
            proc.stdin.write(frame.tobytes())
            if i % 120 == 0:
                print(f'Rendered {i}/{source.FRAMES}', flush=True)
    finally:
        source.master.close()
        source.upper.close()
        proc.stdin.close()
    if proc.wait():
        raise RuntimeError('Render failed')
    print('Wrote', FINAL, flush=True)


if __name__ == '__main__':
    render()
