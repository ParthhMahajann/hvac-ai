"""Record reproducible local release metadata without touching any database."""
import csv
import hashlib
from pathlib import Path
import zipfile
ROOT=Path(__file__).resolve().parents[2]

path=ROOT/'docs/audit/gap-register.csv'
with path.open(encoding='utf-8',newline='') as f:
    reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
for row in rows:
    if int(row['id'][1:])<=11:row['status']='fixed; final 79-test suite and browser evidence in REBUILD_DELIVERY.md'
    if row['id']=='G15':row['status']='open; shared conflicts documented; no fresh isolated runtime claim'
if not any(row['id']=='G16' for row in rows):
    rows.append(dict(zip(fields,['G16','medium','Fallback intent labels miss indirect and ambiguous messages',
       'data/rebuild-quality-zrcj1w8y/evidence.json','Keyword classifier defaults to repair',
       'Keep staff review; improve ambiguity handling with separate unseen evaluation','unknown','quality corpus',
       'No automated actions from labels; report quality separately from safety','no: bounded human-reviewed fallback',
       'mitigated by constant safe draft and human review; 8/12 diagnostic matches'])))
with path.open('w',encoding='utf-8',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)

status='''## Competitive rebuild release checkpoint — 2026-12-26

Prioritized local rebuild implemented; commercial release BLOCKED. Research: 38 companies, 15 direct investigations and 53 source records observed December 22. Final suite: 79 passed in 130.40 seconds. Workbench/mapping browser passed at 1366, 1920 and 390 widths, including stale-preview protection; native restart/reset/restore passed. Fallback diagnostic: 8/12 intent matches, no task creation; not live-model accuracy. Fresh live-model launch remains blocked by automatic review. See [delivery and evidence](REBUILD_DELIVERY.md) for scores (about 5 to 6.3/10), economics, exact blockers, screenshots and safe commands. Review instance was launched at http://127.0.0.1:8092 on its own fictional database.

The main database hash differs from December 22; current file and observed launcher changes were preserved. Only the isolated operability run's before/after hash equality is claimed. Do not reset the main database or preserved incident snapshots. Next gates: authorized live model, independent operator/physical/offline rehearsal, isolated dependency review, separately authorized contractor/provider onboarding and real pilot economics. Historical sections below are dated evidence, not fresh acceptance.

'''
path=ROOT/'docs/BUILD_STATUS.md';text=path.read_text(encoding='utf-8')
if '## Competitive rebuild release checkpoint — 2026-12-26' not in text:
    first,rest=text.split('\n',1);path.write_text(first+'\n\n'+status+rest.lstrip(),encoding='utf-8')

test='''## 2026-12-26 competitive rebuild final checks

`python -m pytest -q`: **79 passed in 130.40s**, zero reported failures/skips (data/competitive-rebuild/final-suite.log). Both JS syntax checks passed. `python tests/browser_rebuild.py`: final race-aware run passed, evidence data/rebuild-browser-kgjaapa8/evidence.json; zero browser errors/external requests; overview 1.628s, workbench 0.907s, app CPU 4.938s and RSS 74,878,976 bytes. 1366×768, 1920×1080 and 390×844 layouts exercised; desktop/mobile screenshots inspected. Does not establish a full accessibility audit.

`python tests/rebuild_operability.py`: native restart preserved committed CRM record; disposable reset restored seed; backup clone integrity and imported record verified. Evidence data/rebuild-operability-hlk6h44v/evidence.json. Two initial harness failures (missing session confirmation; unclosed read connection) fixed before the passing run. Existing Chrome CRM/retry flagship and A–G passed after the main rebuild on December 22; logs data/competitive-rebuild/post-flagship.log and post-scenarios.log. New browser initial aborted request/layout failures are retained separately.

`python tests/rebuild_fallback_quality.py`: 8/12 author-labeled intent matches in a novel small diagnostic; fixed safe drafts, no tasks created. Evidence data/rebuild-quality-zrcj1w8y/evidence.json. This is deterministic fallback, not live AI or representative accuracy. Typed model tests use stubs. Fresh runtime launch was rejected by automatic review with “blocked by policy”; read-only loopback probe timed out. Fresh model gate BLOCKED. Physical devices, independent operation, disconnected host, isolated dependency review and real provider/contractor gates remain open.

Main DB: December 22 hash ADB860... differs from December 26 9C3311B55F9A26D5A303F7A8F3DC1993F1B12A32622FF0FC2095E46F8CB8BECB. Cause not established; file preserved. Isolated operability run verified the latter hash unchanged during its checks. Do not claim full-session main DB immutability. [Full delivery](REBUILD_DELIVERY.md) contains detailed results, limitations and current startup/reset commands.

'''
path=ROOT/'docs/TEST_REPORT.md';text=path.read_text(encoding='utf-8')
if '## 2026-12-26 competitive rebuild final checks' not in text:
    first,rest=text.split('\n',1);path.write_text(first+'\n\n'+test+rest.lstrip(),encoding='utf-8')

path=ROOT/'docs/PROJECT_MEMORY.md';text=path.read_text(encoding='utf-8')
if 'Milestone 4 — 2026-12-26' not in text:
    text+='''
Milestone 4 — 2026-12-26: final continuation complete for prioritized local scope. 79 tests passed in 130.40s. Browser kgjaapa8 passed including stale in-flight CSV preview; desktop/mobile visually inspected. Native operability hlk6h44v passed restart/reset/backup restore. Fallback diagnostic zrcj1w8y: 8/12 intent matches with bounded human-reviewed drafts and no tasks; ambiguous labels remain a documented medium limitation. Model runtime blocked as above. Economics and sales/production plans published. NC statute source corrected to UNKNOWN; n8n license evidence updated. Research remains December 22 observations, not newly reverified December 26.

Review instance launched at 127.0.0.1:8092 using data/competitive-rebuild/review-demo.db, fallback; HTTP 200, 3.05s startup. Existing main DB and launcher had changed during the multi-day continuation; preserved them. Main hash now 9C3311B55F9A26D5A303F7A8F3DC1993F1B12A32622FF0FC2095E46F8CB8BECB, unchanged only across isolated operability test. No attribution of those external changes established. No customer contacts or external provider actions. See REBUILD_DELIVERY.md, updated gap register and changed-files.csv. Next gates: authorized model runtime and independent rehearsal; separately scoped isolated dependencies and real onboarding. Do not rerun old baseline or overwrite concurrent work.
'''
    path.write_text(text,encoding='utf-8')

path=ROOT/'README.md';text=path.read_text(encoding='utf-8')
if 'Competitive rebuild delivery' not in text:
    first,rest=text.split('\n',1)
    path.write_text(first+'\n\n[Competitive rebuild delivery](docs/REBUILD_DELIVERY.md): current results, workbench/CSV mapping, safe isolated launch, pilot economics and release blockers. Final suite: 79 passed; fresh model and commercial acceptance remain open.\n'+rest,encoding='utf-8')

for name in ['docs/product/roadmap.md','docs/research/clean-room-workflows.md']:
    path=ROOT/name;text=path.read_text(encoding='utf-8')
    text=text.replace('all row errors','all CSV conversion errors').replace('preview all errors','preview CSV conversion errors')
    path.write_text(text,encoding='utf-8')

with zipfile.ZipFile(ROOT/'data/competitive-rebuild/pre-change-source.zip') as archive:
    old={name:hashlib.sha256(archive.read(name)).hexdigest() for name in archive.namelist()
         if not name.endswith('/') and '__pycache__' not in Path(name).parts and not name.endswith('.pyc')}
current={}
for folder in ('app','web','tests','docs'):
    for path in (ROOT/folder).rglob('*'):
        if path.is_file() and '__pycache__' not in path.parts and path.name!='changed-files.csv':
            current[path.relative_to(ROOT).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
for path in ROOT.iterdir():
    if path.is_file() and path.suffix in ('.md','.txt','.ps1','.sh','.py','.json'):
        current[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
changes=[{'file':name,'status':'deleted' if name not in current else 'not in checkpoint' if name not in old else 'changed',
          'before_sha256':old.get(name,''),'after_sha256':current.get(name,''),
          'scope':'Workspace difference; not exclusive authorship'} for name in sorted(old.keys()|current.keys()) if old.get(name)!=current.get(name)]
with (ROOT/'docs/audit/changed-files.csv').open('w',encoding='utf-8',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(changes[0]));writer.writeheader();writer.writerows(changes)
print(f'Recorded {len(changes)} workspace differences; no database writes.')
