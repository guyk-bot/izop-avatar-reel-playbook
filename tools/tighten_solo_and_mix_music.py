"""Tighten the spoken pause and mix an Epidemic music bed under the existing Reel."""
from pathlib import Path
import subprocess
import tempfile
import wave

import av
import numpy as np

from finish_multicam_reel import ROOT, QA, ffmpeg

SOURCE = QA / "composite-pre-tightening.mp4"
TRACK = ROOT / "audio/music/a-journalists-dream.mp3"
OUTPUT = QA / "rebuilt-final.mp4"
FPS, RATE = 25, 48000
PAUSE_IN, PAUSE_OUT = 5.12, 6.08
CUT = (PAUSE_OUT - PAUSE_IN) / 2
DURATION = 21.68
SAMPLES = round(DURATION * RATE)

def decode_audio(args):
    pcm = subprocess.check_output([ffmpeg, "-v", "error", *args, "-ac", "2",
                                   "-ar", str(RATE), "-f", "f32le", "pipe:1"])
    return np.frombuffer(pcm, np.float32).reshape(-1, 2).copy()

def rms(samples):
    return float(np.sqrt(np.mean(samples**2)))

def db(gain):
    return round(20*np.log10(max(.00001,float(gain))), 1)

def build_mix(wav, track=TRACK, start=63.20, source=SOURCE):
    voice_filter = (
        f"[0:a]asplit=3[before][pause][after];"
        f"[before]atrim=end={PAUSE_IN},asetpts=PTS-STARTPTS[a];"
        f"[pause]atrim=start={PAUSE_IN}:end={PAUSE_OUT},asetpts=PTS-STARTPTS,"
        f"atempo=2,apad=whole_dur={CUT:.2f},atrim=duration={CUT:.2f}[b];"
        f"[after]atrim=start={PAUSE_OUT},asetpts=PTS-STARTPTS[c];"
        "[a][b][c]concat=n=3:v=0:a=1[dialogue]"
    )
    voice = decode_audio(["-i",str(source),"-filter_complex",voice_filter,
                          "-map","[dialogue]","-t",str(DURATION)])[:SAMPLES]
    assert len(voice)==SAMPLES
    music = decode_audio(["-ss",str(start),"-i",str(track),"-t",str(DURATION),
                          "-af","highpass=f=90,lowpass=f=6800"])[:SAMPLES]
    assert len(music)==SAMPLES
    music *= 10**(-29/20) / rms(music)
    # Smooth the level detector so the bed doesn't jump between individual words.
    mono = np.mean(voice**2, axis=1)
    grid = np.arange(0,len(voice),960)
    power = np.sqrt(np.add.reduceat(mono,grid)/960)
    smooth = np.convolve(power, np.ones(17)/17, mode="same")
    duck = 1-.53*np.clip((smooth-.029)/.087,0,1)
    time = np.arange(SAMPLES)/RATE
    envelope = np.minimum(np.clip(time/.44,0,1),np.clip((DURATION-time)/.64,0,1))
    # A restrained lift when the icons fan out, followed by room for the CTA.
    envelope *= 1 + .13*np.exp(-((time-17.12)/.71)**2)
    music *= (np.interp(np.arange(SAMPLES),grid,duck)*envelope)[:,None]
    mixed = voice + music
    peak=float(np.max(np.abs(mixed)))
    if peak > .985:
        mixed *= .985/peak
    with wave.open(str(wav),"wb") as out:
        out.setparams((2,2,RATE,0,"NONE","not compressed"))
        out.writeframes(np.rint(mixed*32767).astype(np.int16).tobytes())
    print("Dialogue, music and peak dBFS:",db(rms(voice)),db(rms(music)),db(np.max(np.abs(mixed))))

def render():
    with tempfile.TemporaryDirectory(dir=QA) as tmp:
        wav=Path(tmp)/"mix.wav"
        build_mix(wav)
        stage=Path(tmp)/"preview.mp4"
        first,last=round(PAUSE_IN*FPS),round(PAUSE_OUT*FPS)-1
        filt=f"select='not(between(n,{first},{last})*mod(n,2))',setpts=N/(25*TB)"
        subprocess.run([ffmpeg,"-v","error","-y","-i",str(SOURCE),"-i",str(wav),
                        "-vf",filt,"-map","0:v:0","-map","1:a:0","-c:v","libx264",
                        "-preset","veryfast","-crf","17","-c:a","aac","-b:a","256k",
                        "-pix_fmt","yuv420p","-movflags","+faststart",str(stage)],check=True)
        with av.open(str(stage)) as media:
            assert (media.streams.video[0].width,media.streams.video[0].height)==(1080,1920)
            assert media.streams.video[0].frames == round(DURATION*FPS)
            assert all(abs(float(s.duration*s.time_base)-DURATION)<.002 for s in media.streams)
        stage.replace(OUTPUT)

if __name__ == "__main__":
    render()
