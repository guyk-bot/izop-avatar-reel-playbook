"""Prepare a new word timing file from the new creator's clean speaking master.

Run independent transcript verification and listen before accepting a forced alignment:
CTC is forced to follow the supplied script and cannot prove all words were spoken.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import onnxruntime as ort
from huggingface_hub import hf_hub_download

MODEL = 'Xenova/wav2vec2-base-960h'


def align(source, script, aliases):
    vocabulary_path = hf_hub_download(MODEL, 'vocab.json')
    vocabulary = json.loads(Path(vocabulary_path).read_text())
    model_path = hf_hub_download(MODEL, 'onnx/model_quantized.onnx')
    options = ort.SessionOptions()
    options.intra_op_num_threads = 6
    session = ort.InferenceSession(model_path, options, providers=['CPUExecutionProvider'])
    raw = subprocess.check_output([
        imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-i', str(source), '-vn',
        '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'
    ])
    audio = np.frombuffer(raw, dtype=np.float32).copy()
    if len(audio) == 0 or audio.std() < 1e-7:
        raise ValueError('The clean master has no usable speech audio.')
    audio = (audio-audio.mean())/(audio.std()+1e-7)
    inputs = {session.get_inputs()[0].name: audio[None, :]}
    for item in session.get_inputs()[1:]:
        if item.name == 'attention_mask':
            inputs[item.name] = np.ones((1,len(audio)), np.int64)
    logits = session.run(None, inputs)[0][0]
    logits -= logits.max(axis=-1, keepdims=True)
    log_probs = logits - np.log(np.exp(logits).sum(axis=-1, keepdims=True))
    words = script.split()
    blank = vocabulary['<pad>']
    separator = vocabulary['|']
    tokens, owners = [], []
    for index, word in enumerate(words):
        term = re.sub(r"[^A-Z']", '', word.upper())
        term = aliases.get(str(index), aliases.get(term, term))
        if not term or any(char not in vocabulary for char in term):
            raise ValueError(f'Unsupported pronunciation for word {index}: {word}')
        if index:
            tokens.append(separator)
            owners.append(-1)
        tokens.extend(vocabulary[char] for char in term)
        owners.extend([index] * len(term))
    labels = np.full(2*len(tokens)+1, blank, np.int32)
    labels[1::2] = tokens
    frames, states = len(log_probs), len(labels)
    negative = -1e9
    allowed_skip = (np.arange(states) >= 2) & (labels != blank) & (labels != np.roll(labels,2))
    back = np.zeros((frames, states), np.int8)
    previous = np.full(states,negative,np.float32)
    previous[0] = log_probs[0,blank]
    previous[1] = log_probs[0,labels[1]]
    for frame in range(1,frames):
        step = np.concatenate(([negative],previous[:-1]))
        jump = np.where(allowed_skip,np.concatenate(([negative,negative],previous[:-2])),negative)
        scores = np.stack([previous,step,jump])
        choice = scores.argmax(axis=0)
        previous = scores[choice,np.arange(states)]+log_probs[frame,labels]
        back[frame] = choice
    state = states-1 if previous[-1] > previous[-2] else states-2
    if previous[state] < negative/2:
        raise ValueError('The supplied script cannot fit the audio.')
    path = np.empty(frames,np.int32)
    for frame in range(frames-1,-1,-1):
        path[frame] = state
        if frame:
            state -= int(back[frame,state])
    if state not in (0,1):
        raise ValueError('The full script could not be aligned.')
    result = []
    for index,word in enumerate(words):
        chars = [j*2+1 for j,owner in enumerate(owners) if owner == index]
        hits = np.flatnonzero(np.isin(path,chars))
        if not len(hits):
            raise ValueError(f'No phonetic frames matched {word}')
        result.append({
            'word':word, 'start':round(hits[0]*.020,3),
            'end':round((hits[-1]+1)*.020,3),
            'confidence':round(float(np.mean(np.exp(log_probs[hits,labels[path[hits]]]))),3)
        })
    return {'method':'Wav2Vec2 CTC on the new clean speaking master', 'script':script, 'words':result}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--script', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--aliases', type=Path, help='Optional JSON phonetic spellings by normalized word or zero-based word index')
    args = parser.parse_args()
    aliases = {'CLAUDE':'CLOD', 'IZOP':'ISOB'}
    if args.aliases:
        aliases.update(json.loads(args.aliases.read_text(encoding='utf-8')))
    result = align(args.source,args.script.read_text(encoding='utf-8').strip(),aliases)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    low = [(i,w['word'],w['confidence']) for i,w in enumerate(result['words']) if w['confidence'] < .45]
    print(f"Aligned {len(result['words'])} words. Inspect any low-confidence words against the actual audio: {low}")
