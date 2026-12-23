from pathlib import Path
import json,re
import numpy as np
from huggingface_hub import hf_hub_download

ROOT=Path(__file__).resolve().parents[1]
VIDEO=ROOT/'video'
source=VIDEO/'HappyWan - Complete Avatar Preview (Updated CTA).transcript.json'
original=json.loads(source.read_text(encoding='utf8'))
words=original['expected'].split()
old=[w for s in original['segments'] for w in s['words']]
assert len(words)==len(old)==89
vocab=json.loads(Path(hf_hub_download('Xenova/wav2vec2-base-960h','vocab.json',local_files_only=False)).read_text())
blank=vocab['<pad>'];sep=vocab['|']
logits=np.load(ROOT/'captions'/'Caption alignment logits.npy')
logits=logits-logits.max(axis=-1,keepdims=True)
lp=logits-np.log(np.exp(logits).sum(axis=-1,keepdims=True))
# Alternate spellings reflect the recognition model's phonetic readings
# of the brand names. The displayed transcript always uses the exact
# approved words.
pronunciation={'CLAUDE':'CLOD','IZOP':'ISOB'}
tokens=[];owners=[]
for i,word in enumerate(words):
    term=re.sub(r"[^A-Z']",'',word.upper())
    term=pronunciation.get(term,term)
    if i==82:term='ITO'
    if i:tokens.append(sep);owners.append(-1)
    for char in term:
        if char in vocab:tokens.append(vocab[char]);owners.append(i)
labels=np.full(len(tokens)*2+1,blank,np.int32);labels[1::2]=tokens
T,S=lp.shape[0],len(labels);neg=-1e9
# A standard CTC Viterbi search over the known delivered script.
skip=(np.arange(S)>=2)&(labels!=blank)&(labels!=np.roll(labels,2))
back=np.zeros((T,S),np.int8)
previous=np.full(S,neg,np.float32)
previous[0]=lp[0,blank];previous[1]=lp[0,labels[1]]
for t in range(1,T):
    stay=previous
    step=np.concatenate((np.array([neg],np.float32),previous[:-1]))
    jump=np.concatenate((np.array([neg,neg],np.float32),previous[:-2]))
    jump=np.where(skip,jump,neg)
    best=np.stack((stay,step,jump))
    choose=best.argmax(axis=0)
    previous=best[choose,np.arange(S)]+lp[t,labels]
    back[t]=choose
state=S-1 if previous[S-1]>previous[S-2] else S-2
path=np.empty(T,np.int32)
for t in range(T-1,-1,-1):
    path[t]=state
    if t:state-=int(back[t,state])
if state not in (0,1):raise RuntimeError('Unable to fully align the approved words')
aligned=[]
for i,word in enumerate(words):
    chars=[j*2+1 for j,owner in enumerate(owners) if owner==i]
    frames=np.flatnonzero(np.isin(path,chars))
    if not len(frames):raise RuntimeError(f'No frames for {word}')
    start=frames[0]*.020
    end=(frames[-1]+1)*.020
    confidence=float(np.mean(np.exp(lp[frames,labels[path[frames]]])))
    aligned.append(dict(word=word,start=round(start,3),end=round(end,3),confidence=round(confidence,3)))
print('word                     old start      aligned start-end      shift')
for i,(old_word,new) in enumerate(zip(old,aligned)):
    print(f"{i:02d} {new['word']:<19} {old_word['start']:6.2f}       {new['start']:6.2f}-{new['end']:<6.2f}    {new['start']-old_word['start']:+.2f}")
(ROOT/'captions'/'Caption forced alignment.json').write_text(json.dumps(dict(method='Wav2Vec2 CTC forced alignment on clean avatar audio',words=aligned,script=original['expected']),indent=2),encoding='utf8')
