"""Retiming and mixing the exact V8 effects for a different accepted Muse master."""

import argparse
import json
import math
import subprocess
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np

from assemble_split_screen import FPS, file_hash, read_plan


EPISODE = Path(__file__).resolve().parents[1]
SR = 48000
ANCHORS = {'First Fixed': 'first_fixed', 'Upgraded': 'outfit_upgraded',
           'Second Fixed, lighting switch': 'lighting_fixed', 'Done': 'set_done'}
CUE_ASSET_FIELDS = ('action', 'file', 'fileOffset', 'duration', 'peakGain', 'speed')


def archived_cues():
    return json.loads((EPISODE / 'audio/sound-cues.json').read_text(encoding='utf-8-sig'))


def timing_form(reference, boundaries):
    cues = []
    for i, item in enumerate(reference['cues']):
        cue = {key: item[key] for key in CUE_ASSET_FIELDS}
        answer = ANCHORS.get(item['action'])
        cue.update(index=i + 1, time=round(boundaries[answer] / FPS, 6) if answer else None,
                   omittedReason=None)
        cues.append(cue)
    return {'music': reference['music'], 'musicOffset': reference['musicOffset'], 'cues': cues}


def verify_assets(reference):
    provenance = json.loads((EPISODE / 'audio/library/provenance.json').read_text(encoding='utf-8-sig'))
    paths = {reference['music'], *(cue['file'] for cue in reference['cues'])}
    for relative in paths:
        path = EPISODE / relative
        if not path.is_file() or file_hash(path) != provenance[relative]['sha256']:
            raise ValueError(f'Original audio asset missing or modified: {relative}')


def verify_times(form, reference, boundaries, duration):
    expected = timing_form(reference, boundaries)
    if (form['music'], form['musicOffset']) != (expected['music'], expected['musicOffset']):
        raise ValueError('Use the exact archived background track and offset.')
    if len(form['cues']) != len(expected['cues']):
        raise ValueError('Keep every archived cue in the timing form, even when its action is explicitly omitted.')
    end = duration / FPS
    active = []
    last_key_time = -1
    for cue, original in zip(form['cues'], expected['cues']):
        label = f'{original["index"]}. {original["action"]}'
        if any(cue.get(key) != original[key] for key in ('index', *CUE_ASSET_FIELDS)):
            raise ValueError(f'{label}: preserve the original file, excerpt, gain and playback speed.')
        reason = cue.get('omittedReason')
        when = cue.get('time')
        if reason:
            if not isinstance(reason, str) or not reason.strip() or original['time'] is not None or when is not None:
                raise ValueError(f'{label}: only a removed visual action may be omitted, not an answer cue.')
            continue
        if type(when) not in (int, float) or not math.isfinite(when) or when < 0:
            raise ValueError(f'{label}: enter its actual new action time in seconds.')
        if original['time'] is not None and abs(when - original['time']) > 0.0001:
            raise ValueError(f'{label}: accent must start on measured answer frame ({original["time"]:.6f}s).')
        if cue['action'].startswith('Mascot') and when < boundaries['set_done'] / FPS:
            raise ValueError(f'{label}: mascot action must follow the set answer.')
        if cue['action'].startswith('Typing:'):
            if when <= last_key_time:
                raise ValueError(f'{label}: key hits must be chronological.')
            last_key_time = when
        if when + cue['duration'] > end + 0.0001:
            raise ValueError(f'{label}: the effect tail exceeds the new edit. Preserve its ending.')
        active.append(cue)
    return active


def decode(path, start=0, duration=None, filters=None):
    command = [imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error',
               '-ss', str(start), '-i', str(path), '-vn']
    if duration is not None:
        command += ['-t', str(duration)]
    if filters:
        command += ['-af', filters]
    command += ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.check_output(command), np.float32).reshape(-1, 2).copy()


def fit(samples, count):
    return np.pad(samples[:count], ((0, max(0, count - len(samples))), (0, 0)))


def fade(samples, seconds, tail=False):
    count = min(len(samples), round(seconds * SR))
    if count:
        if tail:
            samples[-count:] *= np.linspace(1, 0, count)[:, None]
        else:
            samples[:count] *= np.linspace(0, 1, count)[:, None]


def mix_audio(master, duration, reference, cues, output):
    if output.exists():
        raise ValueError(f'Output already exists: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    seconds = duration / FPS
    count = round(seconds * SR)
    speech = fit(decode(master, duration=seconds, filters='highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=7'), count)
    music = fit(decode(EPISODE / reference['music'], start=reference['musicOffset'], duration=seconds,
                       filters='highpass=f=55,loudnorm=I=-29:TP=-4:LRA=8'), count)
    fade(music, .22)
    fade(music, .65, tail=True)
    mix = speech + music * .75
    bank = {}
    for cue in cues:
        path = EPISODE / cue['file']
        if path not in bank:
            bank[path] = decode(path)
        samples = bank[path]
        start = round(cue['fileOffset'] * SR)
        length = round(cue['duration'] * SR)
        at = np.arange(length) * cue['speed'] + start
        if not length or at[-1] >= len(samples):
            raise ValueError(f'Original effect excerpt unavailable: {cue["action"]}')
        sample = np.column_stack([np.interp(at, np.arange(len(samples)), samples[:, i]) for i in range(2)])
        sample *= cue['peakGain'] / max(.001, float(np.max(np.abs(sample))))
        fade(sample, min(.035, len(sample) / SR / 4), tail=True)
        index = round(cue['time'] * SR)
        mix[index:min(index + length, count)] += sample[:count - index]
    peak = float(np.max(np.abs(mix)))
    if peak > .84:
        mix *= .84 / peak
    with wave.open(str(output), 'wb') as stream:
        stream.setnchannels(2)
        stream.setsampwidth(2)
        stream.setframerate(SR)
        stream.writeframes(np.rint(mix * 32767).astype('<i2').tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--cues', type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--init', action='store_true')
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--output', type=Path)
    args = parser.parse_args()
    master, duration, boundaries, _ = read_plan(args.plan)
    reference = archived_cues()
    verify_assets(reference)
    if args.init:
        if args.cues.exists():
            raise ValueError(f'Cue form already exists: {args.cues}')
        args.cues.parent.mkdir(parents=True, exist_ok=True)
        args.cues.write_text(json.dumps(timing_form(reference, boundaries), indent=2) + '\n', encoding='utf-8')
        print(f'Created {args.cues}; measure remaining cue times against the new edit.')
        return
    form = json.loads(args.cues.read_text(encoding='utf-8-sig'))
    active = verify_times(form, reference, boundaries, duration)
    omitted = len(form['cues']) - len(active)
    print(f'Validated exact music and {len(active)} retimed effect cues ({omitted} documented omissions).')
    if args.output:
        resolved = args.output.with_name(args.output.stem + '-cues.json')
        if resolved.exists():
            raise ValueError(f'Cue output already exists: {resolved}')
        mix_audio(master, duration, reference, active, args.output)
        resolved.write_text(json.dumps({'assetBundle': 'episodes/002-muse-creator-transformation',
                                       **form}, indent=2) + '\n', encoding='utf-8')
        print(f'Created {args.output} and {resolved}')


if __name__ == '__main__':
    main()
