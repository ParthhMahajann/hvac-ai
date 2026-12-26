"""Local speech uploads and fixed synthetic-label OCR. No provider access."""
import os
import subprocess
import wave
from flask import request
from .http_local import Depends, HTTPException
from .db import ROOT
from .voice import transcribe_wav


def register(app, scope):
    @app.post('/api/media/transcribe')
    def media_transcribe(s=Depends(scope)):
        if s[1]=='technician':raise HTTPException(403,'Office role required')
        if request.content_length is None or request.content_length>4_000_000:raise HTTPException(413,'WAV upload limit is 4 MB')
        try:return transcribe_wav(request.get_data(cache=False))
        except (ValueError,EOFError,wave.Error) as exc:raise HTTPException(422,str(exc))
        except Exception as exc:raise HTTPException(503,'Offline transcription unavailable: '+str(exc)[:180])

    @app.get('/api/media/ocr-fixture')
    def media_ocr(s=Depends(scope)):
        if os.name!='nt':return {'available':False,'reason':'Windows OCR unavailable on this platform; verify label manually.'}
        try:
            result=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-File',str(ROOT/'app'/'ocr.ps1'),'-ImagePath',str(ROOT/'web'/'equipment-label.png')],capture_output=True,text=True,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
            if result.returncode or not result.stdout.strip():return {'available':False,'reason':'Windows OCR failed or was blocked by host policy; manual verification required.'}
            return {'available':True,'text':result.stdout.strip()[:5000],'engine':'Windows OCR','requires_verification':True}
        except (OSError,subprocess.TimeoutExpired):return {'available':False,'reason':'Windows OCR unavailable or timed out; manual verification required.'}
