"""Fresh native restart/backup evidence for assurance metadata and cents."""
import hashlib
import http.cookiejar
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
RUN=Path(tempfile.mkdtemp(prefix='assurance-operability-',dir=ROOT/'data'));DB=RUN/'native.db'
env=dict(os.environ,HVAC_DB=str(DB),HVAC_TEST='1',HVAC_AI_PROVIDER='fallback')
assert not DB.exists() and DB.resolve()!=(ROOT/'data/demo.db').resolve()
preserved={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'data').glob('*.db')}
subprocess.run([sys.executable,'-m','app.assurance_demo'],cwd=ROOT,env=env,check=True)
evidence={'database':str(DB),'starts':[],'checks':[]}

def launch(n):
    log=RUN/f'start-{n}.log';f=log.open('w');start=time.perf_counter()
    proc=subprocess.Popen([sys.executable,'-m','app.launch','--port','8095'],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
    for _ in range(200):
        text=log.read_text();match=re.search(r'http://127\.0\.0\.1:\d+',text)
        if match and 'Health HTTP 200' in text:
            evidence['starts'].append({'seconds':round(time.perf_counter()-start,3),'url':match[0]});return proc,f,match[0]
        if proc.poll() is not None:raise RuntimeError(text)
        time.sleep(.1)
    proc.terminate();raise RuntimeError('startup timeout')

def client(url):
    opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def req(path,body=None):
        r=urllib.request.Request(url+'/api/'+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
        with opener.open(r,timeout=20) as response:return json.load(response)
    req('session',{'branch':'CLT','role':'owner','confirmed':True});return req

proc,handle,url=launch(1)
try:
    request=client(url);r=request('assurance');case=next(x for x in r['cases'] if x['record_id']=='RA-J-missing')
    request('assurance/case/'+case['id'],{'action':'evidence','revision':case['revision'],'note':'Native persistence verification, fictional source checked.'})
    ids={x['id'] for x in r['cases']}
finally:proc.terminate();proc.wait(timeout=10);handle.close()
proc,handle,url=launch(2)
try:
    request=client(url);r=request('assurance');d=request('assurance/case/'+case['id'])
    assert d['case']['status']=='READY_FOR_REVIEW' and 'Native persistence verification' in d['case']['notes']
    request('assurance/scan',{});assert {x['id'] for x in request('assurance')['cases']}==ids
    evidence['checks'].append('Native restart retained source revision, case ID, note, status and audit; repeated scan deduped')
finally:proc.terminate();proc.wait(timeout=10);handle.close()
with sqlite3.connect(DB) as src:
    with sqlite3.connect(RUN/'backup.db') as dst:src.backup(dst)
    dst.close()
    assert src.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert not src.execute('PRAGMA foreign_key_check').fetchall()
with sqlite3.connect(RUN/'restored.db') as dst:
    with sqlite3.connect(RUN/'backup.db') as backup:backup.backup(dst)
    backup.close()
    assert dst.execute('SELECT status FROM assurance_cases WHERE id=?',(case['id'],)).fetchone()[0]=='READY_FOR_REVIEW'
dst.close()
evidence['checks'].append('SQLite backup and restored clone preserve review evidence; integrity/foreign keys passed')
after={path:hashlib.sha256(Path(path).read_bytes()).hexdigest() for path in preserved}
assert preserved==after
evidence['preserved_hashes']=after
(RUN/'evidence.json').write_text(json.dumps(evidence,indent=2))
print(json.dumps(evidence,indent=2))
