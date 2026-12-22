"""Assemble a new Muse split-screen with a locked base and explicit cue cuts."""

import argparse
import hashlib
import json
import math
import subprocess
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np


FPS = 24
WIDTH = 1080
PANEL_HEIGHT = 675
CUE_IDS = ('first_fixed', 'outfit_upgraded', 'lighting_fixed', 'set_done', 'walkthrough', 'cta')
LOOKS = ('base', 'charisma', 'outfit', 'lighting', 'set', 'walkthrough', 'cta')


def file_hash(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def local_asset(root, value):
    relative = Path(value)
    path = (root / relative).resolve()
    if relative.is_absolute() or not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f'Invalid or missing episode-relative asset: {value}')
    return path


def frame_count(path):
    cap = cv2.VideoCapture(str(path))
    try:
        if not cap.isOpened():
            raise ValueError(f'Cannot open video: {path}')
        count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        rate = cap.get(cv2.CAP_PROP_FPS)
        if count <= 0 or rate <= 0:
            raise ValueError(f'Cannot measure video frames: {path}')
        return math.floor(count * FPS / rate + 0.0001)
    finally:
        cap.release()


def read_plan(plan_path):
    root = plan_path.resolve().parent
    data = json.loads(plan_path.read_text(encoding='utf-8-sig'))
    if data['fps'] != FPS:
        raise ValueError(f'The episode plan must use {FPS} fps.')
    master = local_asset(root, data['master'])
    if file_hash(master) != data['masterSha256'].lower():
        raise ValueError('The approved base master SHA-256 does not match. Check the master before continuing.')
    duration = data['durationFrames']
    if type(duration) is not int or duration <= 0 or duration > frame_count(master):
        raise ValueError('Set durationFrames to the measured length of the accepted master.')
    cues = data['cues']
    if tuple(cue['id'] for cue in cues) != CUE_IDS:
        raise ValueError('All six speech cues must be present in script order.')
    boundaries = {'start': 0}
    last = 0
    for cue in cues:
        frame = cue['frame']
        spoken = cue['spoken']
        if type(frame) is not int or not last < frame < duration:
            raise ValueError(f'Measure the actual spoken frame for {cue["id"]}; cue frames must increase.')
        if not spoken or '<' in spoken:
            raise ValueError(f'Enter the actual spoken words for {cue["id"]}.')
        boundaries[cue['id']] = frame
        last = frame
    boundaries['end'] = duration

    entries = data['topSegments']
    if tuple(item['look'] for item in entries) != LOOKS:
        raise ValueError('Use the seven ordered fixed-look top segments from the template.')
    segments = []
    used = set()
    anchors = ('start', *CUE_IDS, 'end')
    for i, item in enumerate(entries):
        if (item['startCue'], item['endCue']) != (anchors[i], anchors[i + 1]):
            raise ValueError(f'{item["look"]} must start and end at its measured speech boundaries.')
        start, end = boundaries[anchors[i]], boundaries[anchors[i + 1]]
        path = local_asset(root, item['file'])
        offset = item['sourceStartFrame']
        if type(offset) is not int or offset < 0:
            raise ValueError(f'Enter a conformed source-in frame for {item["look"]}.')
        if i == 0 and (path != master or offset != 0):
            raise ValueError('Opening top segment must use the same original base master from frame zero.')
        if i > 0 and (path == master or path in used):
            raise ValueError(f'{item["look"]} requires its own fixed-look or assembled walkthrough clip.')
        if offset + end - start > frame_count(path):
            raise ValueError(f'Top clip {item["look"]} has insufficient aligned frames.')
        used.add(path)
        segments.append({'look': item['look'], 'start': start, 'end': end, 'path': path, 'offset': offset})
    return master, duration, boundaries, segments


class FrameReader:
    """Read consecutive frames on the common 24 fps timeline without looping."""

    def __init__(self, path):
        self.cap = cv2.VideoCapture(str(path))
        self.rate = self.cap.get(cv2.CAP_PROP_FPS)
        self.index = -1
        self.image = None

    def get(self, frame):
        target = math.floor(frame * self.rate / FPS + 0.0001)
        if target < self.index or target > self.index + 30:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, target)
            self.index = target - 1
        while self.index < target:
            ok, self.image = self.cap.read()
            if not ok:
                raise ValueError(f'Video ended before required frame {frame}.')
            self.index += 1
        return self.image

    def close(self):
        self.cap.release()


def panel(frame):
    height, width = frame.shape[:2]
    crop_width = min(width, round(height * WIDTH / PANEL_HEIGHT))
    crop_height = min(height, round(width * PANEL_HEIGHT / WIDTH))
    x, y = (width - crop_width) // 2, (height - crop_height) // 2
    return cv2.resize(frame[y:y + crop_height, x:x + crop_width], (WIDTH, PANEL_HEIGHT), interpolation=cv2.INTER_CUBIC)


def render(master, duration, segments, output):
    if output.exists():
        raise ValueError(f'Output already exists: {output}')
    output.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    command = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-n',
               '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{WIDTH}x{PANEL_HEIGHT * 2}', '-r', str(FPS), '-i', '-',
               '-i', str(master), '-map', '0:v:0', '-map', '1:a:0', '-t', str(duration / FPS),
               '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p',
               '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(output)]
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    base = FrameReader(master)
    try:
        for segment in segments:
            top = None if segment['path'] == master else FrameReader(segment['path'])
            try:
                for frame in range(segment['start'], segment['end']):
                    bottom = panel(base.get(frame))
                    upper = bottom if top is None else panel(top.get(segment['offset'] + frame - segment['start']))
                    process.stdin.write(np.vstack((upper, bottom)).tobytes())
            finally:
                if top is not None:
                    top.close()
    finally:
        base.close()
        process.stdin.close()
        status = process.wait()
    if status or frame_count(output) != duration:
        raise RuntimeError('Assembly did not produce the expected number of video frames.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--output', type=Path)
    args = parser.parse_args()
    master, duration, boundaries, segments = read_plan(args.plan)
    for segment in segments:
        print(f'{segment["look"]}: frames {segment["start"]}–{segment["end"] - 1}')
    print(f'Validated master hash and {len(boundaries) - 2} actual cue boundaries, {duration} frames.')
    if args.output:
        render(master, duration, segments, args.output)
        print(f'Created {args.output}')


if __name__ == '__main__':
    main()
