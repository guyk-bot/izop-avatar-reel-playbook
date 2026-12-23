from pathlib import Path
from faster_whisper import WhisperModel
import argparse, json, re, subprocess, difflib
import imageio_ffmpeg, numpy as np

root = Path(__file__).resolve().parents[1]
video_dir = root / 'video'
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
model = WhisperModel('base.en', device='cpu', compute_type='int8', local_files_only=False)

def normalize(words):
    text = re.sub(r"[^a-z0-9' ]", '', words.lower())
    return re.sub(r'\bcloud\b', 'claude', text).split()

def transcribe(path):
    pcm = subprocess.check_output([ffmpeg, '-v', 'error', '-i', str(path), '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'])
    samples = np.frombuffer(pcm, dtype=np.float32).copy()
    segments, info = model.transcribe(samples, language='en', beam_size=5,
                                      word_timestamps=True, vad_filter=False,
                                      initial_prompt='Claude, iZop Studio, Instagram, Plugins, AI.')
    return [dict(start=s.start, end=s.end, text=s.text.strip(),
                 words=[dict(start=w.start, end=w.end, word=w.word.strip()) for w in s.words])
            for s in segments]

def check(path, expected):
    transcript = transcribe(path)
    spoken = ' '.join(s['text'] for s in transcript)
    target, actual = normalize(expected), normalize(spoken)
    changes = []
    for tag, a, b, c, d in difflib.SequenceMatcher(None, target, actual, autojunk=False).get_opcodes():
        if tag != 'equal':
            changes.append(dict(kind=tag, expected=' '.join(target[a:b]), heard=' '.join(actual[c:d])))
    words = [word for s in transcript for word in s['words']]
    duration = words[-1]['end'] - words[0]['start'] if words else 0
    result = dict(file=path.name, expected=expected, heard=spoken, differences=changes,
                  spoken_seconds=duration, words_per_minute=round(len(actual)*60/duration,1) if duration else 0,
                  segments=transcript)
    path.with_suffix('.transcript.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    print(json.dumps({k:v for k,v in result.items() if k!='segments'}, ensure_ascii=False))
    return result

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('paths', nargs='+', type=Path)
    args = parser.parse_args()
    request = json.loads((root/'prompts/Regeneration request.json').read_text(encoding='utf-8-sig'))
    for path, take in zip(args.paths, request['takes']):
        check(path, take['request']['dialogue'])
