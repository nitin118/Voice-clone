import hashlib,json,os
from pathlib import Path
os.environ['HF_HUB_DISABLE_XET']='1'
from huggingface_hub import hf_hub_download
root=Path(__file__).resolve().parent
manifest=json.loads((root/'manifest.json').read_text())
for name,digest in manifest['files'].items():
    path=root/'tmodel'/name
    if not path.exists():
        hf_hub_download('ResembleAI/chatterbox-turbo',name,revision=manifest['revision'],local_dir=root/'tmodel')
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
            raise RuntimeError('Checksum mismatch for '+name)
    print('Verified',name)

import soundfile as sf
import numpy as np
ref=root/'turbo-ref.wav'
if not ref.exists():
    matches=list(root.parent.glob('COPY MY AMERICAN ACCENT*.mp3'))
    if len(matches)!=1:
        raise RuntimeError('Expected the original lesson MP3 in the repository root.')
    with sf.SoundFile(matches[0]) as lesson:
        lesson.seek(61*lesson.samplerate)
        frames=round(7.55*lesson.samplerate)
        clip=lesson.read(frames,always_2d=True).mean(axis=1)
        if len(clip)!=frames or np.max(abs(clip))<.01:
            raise RuntimeError('Invalid reference audio')
        sf.write(ref,clip,lesson.samplerate)
print('Voice reference ready')
