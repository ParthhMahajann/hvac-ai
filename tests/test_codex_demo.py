"""Manual, fictional-only Codex provider regression tests."""
import json
import subprocess
from types import SimpleNamespace
from pathlib import Path
from test_workflows import client
from app.db import connect, one, insert
from app import agents


def case_url(c):
    cases = c.get('/api/assurance').json['cases']
    row = next(x for x in cases if x['record_id'] == 'Q0000')
    return '/api/assurance/case/' + row['id']


def test_codex_requires_per_case_confirmation(client):
    r = client.post(case_url(client)+'/analyze', json={'provider':'codex'})
    assert r.status_code == 403


def test_codex_disabled_without_fictional_demo_gate(client):
    r = client.post(case_url(client)+'/analyze', json={'provider':'codex','confirmed_demo':True})
    assert r.status_code == 403


def test_explicit_codex_returns_validated_proposal_no_effects(client, monkeypatch):
    from app import codex_provider
    monkeypatch.setattr(codex_provider, 'enabled', lambda c: True)
    calls=[]
    def generate(prompt, ids):
        calls.append(prompt)
        return {'category':'warranty','evidence':[ids[0]],'action':'request_human_review','uncertainty':'medium'}
    monkeypatch.setattr(codex_provider, 'generate', generate)
    url=case_url(client)
    with connect() as db:
        before=one(db,'SELECT count(*) n FROM interactions')['n']
    r=client.post(url+'/analyze',json={'provider':'codex','confirmed_demo':True})
    assert r.status_code == 200,r.json
    assert r.json['mode']=='codex-demo' and r.json['model']=='gpt-6.1-terra'
    assert r.json['draft']==agents.DRAFT and len(calls)==1
    assert client.get(url).json['case']['proposal']['mode']=='codex-demo'
    with connect() as db: assert one(db,'SELECT count(*) n FROM interactions')['n']==before


def test_codex_foreign_evidence_fails_closed(client, monkeypatch):
    from app import codex_provider
    monkeypatch.setattr(codex_provider, 'enabled', lambda c: True)
    monkeypatch.setattr(codex_provider, 'generate', lambda p, ids:{'category':'warranty','evidence':['FOREIGN'],'action':'suggest_callback','uncertainty':'low'})
    r=client.post(case_url(client)+'/analyze',json={'provider':'codex','confirmed_demo':True})
    assert r.status_code==200
    assert r.json['mode']=='fallback' and r.json['action']=='request_human_review'
    assert r.json['draft']==agents.DRAFT


def test_nonowner_cannot_use_subscription_even_if_enabled(client, monkeypatch):
    from app import codex_provider
    monkeypatch.setattr(codex_provider,'enabled',lambda c:True)
    url=case_url(client)
    client.post('/api/session',json={'branch':'CLT','role':'advisor','confirmed':True})
    r=client.post(url+'/analyze',json={'provider':'codex','confirmed_demo':True})
    assert r.status_code==403


def test_default_local_review_does_not_call_codex(client, monkeypatch):
    from app import codex_provider
    def forbidden(*args): raise AssertionError('Codex must never run automatically')
    monkeypatch.setattr(codex_provider,'generate',forbidden)
    r=client.post(case_url(client)+'/analyze',json={})
    assert r.status_code==200 and r.json['mode']=='fallback'


def test_adapter_rejects_tool_event_and_strips_api_credentials(monkeypatch,tmp_path):
    from app import codex_provider
    monkeypatch.setenv('OPENAI_API_KEY','test-secret-not-real')
    monkeypatch.setenv('CODEX_API_KEY','test-secret-not-real')
    monkeypatch.setenv('CODEX_ACCESS_TOKEN','test-secret-not-real')
    monkeypatch.setattr(codex_provider.shutil,'which',lambda _: 'codex.exe')
    invocations=[]
    def fake_run(args,**kwargs):
        assert all(k not in kwargs['env'] for k in ('OPENAI_API_KEY','CODEX_API_KEY','CODEX_ACCESS_TOKEN'))
        invocations.append(args)
        if 'login' in args:return SimpleNamespace(returncode=0,stdout='Logged in using ChatGPT',stderr='')
        output=Path(args[args.index('--output-last-message')+1])
        output.write_text(json.dumps({'category':'warranty','evidence':['Q1'],'action':'request_human_review','uncertainty':'low'}),encoding='utf-8')
        return SimpleNamespace(returncode=0,stdout=json.dumps({'type':'item.completed','item':{'type':'command_execution'}}),stderr='')
    monkeypatch.setattr(codex_provider.subprocess,'run',fake_run)
    import pytest
    with pytest.raises(ValueError,match='tool'):
        codex_provider.generate('Synthetic prompt. No tools.',['Q1'])
    assert len(invocations)==2
def test_approval_rejects_stale_selected_channel_with_fresh_alternative(client):
    from datetime import timedelta
    from app.db import now,dt,stamp
    with connect() as c:
        u=one(c,"SELECT * FROM customers WHERE id='C0000'")
        current=now(c)
        c.execute("UPDATE contact_permissions SET recorded_at=? WHERE customer='C0000' AND channel='email' AND purpose='estimate'",(stamp(dt(current)-timedelta(days=100)),))
        c.execute("INSERT OR REPLACE INTO contact_permissions VALUES (?,?,?,?,?,?,?)",('C0000','sms','estimate',1,u['phone'],'synthetic test',current))
    url=case_url(client)
    assert client.post(url+'/analyze',json={}).status_code==200
    rev=client.get(url).json['case']['revision']
    r=client.post(url,json={'action':'approve','revision':rev,'confirmed':True,'note':'Synthetic stale selected channel','channel':'email','draft':'Please arrange an advisor callback.'})
    assert r.status_code == 409