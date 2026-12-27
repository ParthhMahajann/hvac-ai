"""Exercise two independent fictional tenants and their real office HTTP entry points."""
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import time

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
RUN = Path(tempfile.mkdtemp(prefix='office-browser-', dir=ROOT/'data'))
os.environ.update(HVAC_TEST='1', HVAC_DB=str(RUN/'unused.db'), HVAC_CODEX_DEMO='0', HVAC_AI_PROVIDER='fallback')
checks, errors, external = [], [], []
servers = []
password = secrets.token_urlsafe(24)


def office_command(secret, *args):
    # Enter a disposable passphrase via stdin without writing credentials to disk.
    create = """import sys
from app import office_cli
password = sys.stdin.readline().strip()
office_cli.getpass = lambda _: password
office_cli.main()"""
    return subprocess.run([sys.executable, '-c', create, *args], cwd=ROOT,
                          input=secret+'\n', text=True, check=True, capture_output=True).stdout


def provision(tenant):
    office_command(password, 'create', tenant)
    return ROOT / 'data' / ('office-' + tenant) / 'office.db'


def start(tenant, db, port):
    log = RUN / (tenant + str(port) + '.log')
    env = dict(os.environ, HVAC_DB=str(db), HVAC_EXPECT_OFFICE=tenant)
    with log.open('w') as stream:
        process = subprocess.Popen([sys.executable, '-m', 'app.launch','--port',str(port)],
                                   env=env, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
    servers.append(process)
    for _ in range(300):
        output = log.read_text(errors='replace')
        if 'Health HTTP 200' in output:
            return re.search(r'http://127\.0\.0\.1:\d+', output)[0]
        if process.poll() is not None:
            raise RuntimeError(output)
        time.sleep(.1)
    raise TimeoutError('Office launch')


def sign_in(page, url):
    page.goto(url)
    page.get_by_label('Username').fill('owner')
    page.get_by_label('Passphrase').fill(password)
    page.get_by_role('button', name='Sign in', exact=True).click()
    page.locator('#raRows tr').first.wait_for(timeout=60000)


def run():
    north, south = ('test-' + secrets.token_hex(5) for _ in range(2))
    db1, db2 = provision(north), provision(south)
    a, b = start(north, db1, 8125), start(south, db2, 8126)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
        page = browser.new_page(viewport={'width':1366,'height':768})
        page.on('pageerror',lambda error: errors.append(str(error)))

        def loopback(route):
            if route.request.url.startswith((a+'/', b+'/')):
                route.continue_()
            else:
                external.append(route.request.url)
                route.abort()
        page.route('**/*', loopback)
        sign_in(page, a)
        assert page.request.post(a+'/api/session',data={'role':'owner','branch':'CLT','confirmed':True}).status == 403
        assert page.request.get(b+'/api/assurance/export').status == 401
        cookies = page.context.cookies()
        cookie = next(item for item in cookies if item['name'] == 'office_' + north)
        forged = p.request.new_context(extra_http_headers={'Cookie':'office_'+south+'='+cookie['value']})
        assert forged.get(b+'/api/assurance').status == 401
        checks.append('Tenant session replay denied including renamed cookie')
        page.locator('#raNext').click()
        assert 'Page 2' in page.locator('#raCount').inner_text()
        page.locator('#raPrevious').click()
        page.locator('#raSearch').fill('RA-J-missing')
        page.locator('#raRows [data-ra-case]').click()
        page.locator('#raNote').fill('North-only review note')
        page.locator('[data-ra=decision]').click()
        page.locator('#raDetail .log').get_by_text('North-only review note', exact=True).wait_for(timeout=60000)
        assert 'North-only review note' in page.request.get(a+'/api/assurance/export?q=RA-J-missing').text()
        checks.append('Named review and filtered export')
        page.locator('#openReviews').click()
        page.locator('#interval').select_option('15')
        page.get_by_role('button',name='Enable or update reviews').click()
        page.get_by_text('Scheduled reviews · Active',exact=False).wait_for()
        for _ in range(40):
            if page.request.get(a+'/api/reviews').json()['runs']:
                break
            time.sleep(1)
        page.locator('#refreshSchedule').click()
        page.locator('.reviewInbox article').first.wait_for()
        page.screenshot(path=str(RUN/'office.png'))
        page.set_viewport_size({'width':390,'height':844})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=str(RUN/'mobile.png'))
        page.locator('.reviewInbox button').first.click()
        page.locator('#raDetail h2').wait_for()
        page.locator('#pauseSchedule').click()
        page.get_by_text('Scheduled reviews · Paused',exact=False).wait_for()
        checks.append('Real scheduled review, inbox, phone width and pause')
        page.set_viewport_size({'width':1366,'height':768})
        sign_in(page,b)
        assert 'North-only review note' not in page.request.get(b+'/api/assurance/export?q=RA-J-missing').text()
        assert not page.request.get(b+'/api/reviews').json()['runs']
        page.locator('#signOut').click()
        page.get_by_label('Passphrase').wait_for()
        assert page.request.get(b+'/api/assurance').status == 401
        assert page.request.get(a+'/api/assurance').status == 200
        checks.append('Independent records, exports, schedules and logout')
        page.goto(a)
        page.get_by_text('Branch access and sign-in history').click()
        page.once('dialog', lambda dialog: dialog.accept())
        page.get_by_role('button', name='Sign out all sessions', exact=True).click()
        page.get_by_label('Passphrase').wait_for()
        assert page.request.get(a+'/api/workspace').status == 401
        checks.append('Owner access history and sign-out across sessions')
        browser.close()
    servers[0].terminate()
    servers[0].wait(timeout=10)
    with sqlite3.connect(db1) as c:
        assert c.execute('SELECT count(*) FROM review_runs').fetchone()[0] == 1
        assert c.execute('SELECT count(*) FROM review_inbox').fetchone()[0] > 0
        c.execute('UPDATE review_schedule SET enabled=1,next_at=0 WHERE branch="CLT"')
        before = [c.execute('SELECT count(*) FROM '+table).fetchone()[0] for table in ('interactions','payments','invoices','tasks')]
    c.close()
    start(north,db1,8127)
    for _ in range(30):
        with sqlite3.connect(db1) as c:
            runs = c.execute('SELECT count(*) FROM review_runs').fetchone()[0]
        c.close()
        if runs == 2:
            break
        time.sleep(1)
    assert runs == 2
    with sqlite3.connect(db1) as c:
        assert before == [c.execute('SELECT count(*) FROM '+table).fetchone()[0] for table in ('interactions','payments','invoices','tasks')]
    c.close()
    checks.append('Catch-up after restart, stable simulated contact, invoice, payment and task counts')
    archive_password = secrets.token_urlsafe(24)
    archive_id = office_command(archive_password, 'backup', north).split()[-1]
    clone = 'clone-' + secrets.token_hex(5)
    office_command(archive_password, 'restore', north, '--archive', archive_id, '--into', clone)
    from contextlib import closing
    clone_path = ROOT / 'data' / ('office-' + clone) / 'office.db'
    with closing(sqlite3.connect(clone_path)) as restored:
        assert restored.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
        assert not restored.execute('PRAGMA foreign_key_check').fetchone()
        assert not restored.execute('SELECT 1 FROM office_users').fetchone()
        assert not restored.execute('SELECT 1 FROM review_schedule WHERE enabled').fetchone()
        assert restored.execute("SELECT 1 FROM assurance_cases WHERE notes LIKE '%North-only review note%'").fetchone()
        with closing(sqlite3.connect(db1)) as source:
            for query in ('SELECT id,amount FROM payments ORDER BY id', 'SELECT id,total FROM invoices ORDER BY id'):
                assert source.execute(query).fetchall() == restored.execute(query).fetchall()
    office_command(secrets.token_urlsafe(24),'account',clone,'--user','reviewer','--role','owner')
    checks.append('Encrypted backup and fresh office restore with exact ledgers, cleared users and paused schedules')
    assert not errors and not external


if __name__ == '__main__':
    try:
        run()
    finally:
        for process in servers:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=10)
        evidence = dict(checks=checks, errors=errors, external=external, run=str(RUN))
        (RUN/'evidence.json').write_text(json.dumps(evidence,indent=2))
        print(evidence)
