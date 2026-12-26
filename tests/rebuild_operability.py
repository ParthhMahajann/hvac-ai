"""Fresh native process restart, reset and restore; never opens main DB for writing."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
import http.cookiejar
from contextlib import closing

ROOT=Path(__file__).resolve().parents[1]
RUN=Path(tempfile.mkdtemp(prefix='rebuild-operability-',dir=ROOT/'data'))
DB=RUN/'demo.db'
env=dict(os.environ,HVAC_DB=str(DB),HVAC_TEST='1',HVAC_AI_PROVIDER='fallback')
original=hashlib.sha256((ROOT/'data/demo.db').read_bytes()).hexdigest()
results={'database':str(DB),'checks':[],'starts':[]}

def launch(number):
    path=RUN/f'launch-{number}.log'
    handle=path.open('w',encoding='utf-8')
    began=time.perf_counter()
    proc=subprocess.Popen([sys.executable,'-m','app.launch'],cwd=ROOT,env=env,stdout=handle,stderr=subprocess.STDOUT)
    for _ in range(200):
        text=path.read_text(encoding='utf-8')
        match=re.search(r'http://127\.0\.0\.1:\d+',text)
        if match and 'Health HTTP 200' in text:
            results['starts'].append({'seconds':round(time.perf_counter()-began,3),'url':match[0]})
            return proc,handle,match[0]
        if proc.poll() is not None:raise RuntimeError(text)
        time.sleep(.1)
    proc.terminate();proc.wait(timeout=10);handle.close()
    raise RuntimeError('Native launch health timed out')

def stop(proc,handle):
    proc.terminate();proc.wait(timeout=10);handle.close()

def client(url):
    opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def request(path,body=None):
        req=urllib.request.Request(url+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
        with opener.open(req,timeout=10) as res:return json.load(res)
    request('/api/session',{'branch':'CLT','role':'owner','confirmed':True})
    return request

proc,handle,url=launch(1)
try:
    request=client(url)
    p=request('/api/crm/preview',{'source':'restart-check','records':[{'entity':'customers','external_id':'persistent-household','updated_at':'2027-01-04T09:00','data':{'name':'Fictional Restart Household','email':'restart@example.test'}}]})
    assert not p['errors'],p
    request('/api/crm/commit',{'token':p['token'],'confirmed':True})
finally:stop(proc,handle)
proc,handle,url=launch(2)
try:
    request=client(url)
    assert request('/api/recovery-workbench')['branch']=='CLT'
    with closing(sqlite3.connect(DB)) as c:
        assert c.execute("SELECT count(*) FROM customers WHERE email='restart@example.test'").fetchone()[0]==1
        assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    results['checks'].append('Native restart preserved committed CRM record and returned branch workbench')
finally:stop(proc,handle)
with (RUN/'reset.log').open('w',encoding='utf-8') as output:
    subprocess.run([sys.executable,'-m','app.seed','--reset'],cwd=ROOT,env=env,stdout=output,stderr=subprocess.STDOUT,check=True)
with closing(sqlite3.connect(DB)) as c:
    assert c.execute("SELECT count(*) FROM customers WHERE email='restart@example.test'").fetchone()[0]==0
    assert c.execute('SELECT count(*) FROM customers').fetchone()[0]==1200
results['checks'].append('Disposable reset restored 1200 seeded households')
restored=RUN/'restored.db';shutil.copy2(DB.with_suffix('.backup.db'),restored)
with closing(sqlite3.connect(restored)) as c:
    assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert c.execute("SELECT count(*) FROM customers WHERE email='restart@example.test'").fetchone()[0]==1
results['checks'].append('Backup clone integrity and committed CRM record verified')
assert hashlib.sha256((ROOT/'data/demo.db').read_bytes()).hexdigest()==original
results['main_db_sha256']=original
(RUN/'evidence.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results,indent=2));print('Evidence:',RUN)
