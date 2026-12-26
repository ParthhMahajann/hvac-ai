"""Offline voice fixture transcription. No automatic model download."""
from pathlib import Path
import wave, time, io, threading
from .db import ROOT
_model=None
_lock=threading.Lock()
def transcribe_fixture():
    return transcribe_wav((ROOT/'web'/'voice-fixture.wav').read_bytes())

def transcribe_wav(data):
    if not _lock.acquire(blocking=False):raise RuntimeError('Transcription busy; try again shortly.')
    try:return _transcribe_wav(data)
    finally:_lock.release()

def _transcribe_wav(data):
    global _model
    if not 44<=len(data)<=4_000_000:raise ValueError('WAV must be under 4 MB')
    with wave.open(io.BytesIO(data),'rb') as f:
        rate=f.getframerate();channels=f.getnchannels();frames=f.getnframes()
        if f.getsampwidth()!=2 or channels not in (1,2) or not 8000<=rate<=48000 or not 0<frames/rate<=20:raise ValueError('Use 16-bit PCM mono/stereo WAV, 8–48 kHz, at most 20 seconds')
        pcm=f.readframes(frames)
        if len(pcm)!=frames*channels*2:raise ValueError('Truncated WAV')
    import numpy as np, torch
    # Whisper imports Numba solely for optional word timestamp alignment.
    # This host has an incompatible Numba/NumPy pair. Disable the unused
    # JIT decorators locally during import, without touching global packages.
    import sys, types
    try:
        import numba
    except ImportError:
        shim=types.ModuleType('numba')
        shim.jit=lambda *args,**kw: (lambda fn:fn)
        sys.modules['numba']=shim
        try:import whisper
        finally:sys.modules.pop('numba',None)
    else:import whisper
    from scipy.signal import resample_poly
    from math import gcd
    p=Path.home()/'.cache'/'whisper'/'base.en.pt'
    if not p.is_file():raise RuntimeError('Whisper base.en model unavailable; use typed input.')
    t=time.perf_counter()
    torch.set_num_threads(4)
    if _model is None:_model=whisper.load_model(str(p),device='cpu')
    load=time.perf_counter()-t
    samples=np.frombuffer(pcm,dtype=np.int16).astype(np.float32)/32768
    if channels>1:samples=samples.reshape(-1,channels).mean(axis=1)
    if rate!=16000:
        g=gcd(rate,16000);samples=resample_poly(samples,16000//g,rate//g).astype(np.float32)
    start=time.perf_counter()
    r=_model.transcribe(samples,fp16=False,language='en')
    return {'text':r['text'].strip(),'model':'Whisper base.en CPU','load_seconds':round(load,2),'inference_seconds':round(time.perf_counter()-start,2)}
if __name__=='__main__':print(transcribe_fixture())

