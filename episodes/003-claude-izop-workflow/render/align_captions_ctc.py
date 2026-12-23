from pathlib import Path
import json, re, subprocess
import numpy as np
import onnxruntime as ort
from huggingface_hub import hf_hub_download
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parents[1]
VIDEO=ROOT/'video'
SOURCE=VIDEO/'HappyWan - Complete Avatar Preview (Updated CTA).mp4'
MODEL='Xenova/wav2vec2-base-960h'
vocab=json.loads(Path(hf_hub_download(MODEL,'vocab.json',local_files_only=False)).read_text())
model_path=hf_hub_download(MODEL,'onnx/model_quantized.onnx',local_files_only=False)
options=ort.SessionOptions()
options.intra_op_num_threads=6
options.inter_op_num_threads=1
session=ort.InferenceSession(model_path,options,providers=['CPUExecutionProvider'])
sr=16000
audio=np.frombuffer(subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',str(SOURCE),'-vn','-ac','1','-ar',str(sr),'-f','f32le','-']),np.float32).copy()
audio=(audio-audio.mean())/(audio.std()+1e-7)
inputs={session.get_inputs()[0].name:audio.reshape(1,-1).astype(np.float32)}
for inp in session.get_inputs()[1:]:
    if inp.name=='attention_mask':inputs[inp.name]=np.ones((1,len(audio)),np.int64)
print('Running local speech alignment model...',flush=True)
logits=session.run(None,inputs)[0][0]
np.save(ROOT/'captions'/'Caption alignment logits.npy',logits)
inverse={v:k for k,v in vocab.items()}
blank=vocab['<pad>']
greedy=np.argmax(logits,axis=-1)
collapsed=[(i,inverse[int(c)]) for i,c in enumerate(greedy) if c!=blank and (i==0 or c!=greedy[i-1])]
print('CTC heard:',''.join(c for _,c in collapsed).replace('|',' '))
print('Output:',logits.shape,'audio duration',len(audio)/sr)
