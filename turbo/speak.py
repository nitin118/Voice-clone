import os,time,textwrap
from pathlib import Path
root=Path(__file__).resolve().parent
os.environ.update(HF_HUB_OFFLINE='1',XDG_CACHE_HOME=str(root/'cache'),OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1')
lines=[piece for line in (root/'script.txt').read_text(encoding='utf-8-sig').splitlines()
       for piece in textwrap.wrap(line,180,break_long_words=False,break_on_hyphens=False)]
if not lines:
    raise SystemExit('Enter text in script.txt first.')
start=time.monotonic()
import torch, soundfile as sf, numpy as np
from chatterbox.tts_turbo import ChatterboxTurboTTS
torch.manual_seed(42)
torch.set_num_threads(3)
model=ChatterboxTurboTTS.from_local(root/'tmodel','cpu')
model.prepare_conditionals(str(root/'turbo-ref.wav'),exaggeration=0)
print('Ready in',round(time.monotonic()-start,1),'seconds')
out=root/'output'
out.mkdir(exist_ok=True)
name=time.strftime('voice-%Y%m%d-%H%M%S')
with sf.SoundFile(out/(name+'.wav'),'w',model.sr,1) as wav, sf.SoundFile(out/(name+'.mp3'),'w',model.sr,1,format='MP3') as mp3:
    for i,line in enumerate(lines):
        print(i+1,'of',len(lines),flush=True)
        x=model.generate(line).numpy().flatten()
        if not np.isfinite(x).all() or np.max(abs(x))<.01:
            raise RuntimeError('Invalid audio')
        for stream in (wav,mp3):
            if i: stream.write(np.zeros(round(.18*model.sr)))
            stream.write(np.clip(x,-1,1))
print(out/name,'WAV and MP3 in',round(time.monotonic()-start,1),'seconds')
