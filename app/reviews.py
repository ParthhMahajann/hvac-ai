"""Persistent internal review schedules. All deadlines for cases use the demo clock."""
import json
import logging
import threading
import time

from flask import request, session

from . import assurance, triage
from .db import connect, one, rows, now
from .http_local import HTTPException


def initialize(c):
    c.execute("""CREATE TABLE review_schedule(
        branch TEXT PRIMARY KEY, enabled INTEGER, minutes INTEGER, next_at INTEGER,
        failures INTEGER, updated_by TEXT)""")
    c.execute("""CREATE TABLE review_runs(
        branch TEXT, started INTEGER, outcome TEXT, items INTEGER, error TEXT)""")
    c.execute("""CREATE TABLE review_inbox(
        branch TEXT, case_id TEXT PRIMARY KEY, revision TEXT, priority INTEGER,
        topic TEXT, next_step TEXT, evidence TEXT)""")
    c.executemany("INSERT INTO review_schedule VALUES(?,0,60,0,0,'system')", [('CLT',),('RDU',)])


def collect(c, branch):
    assurance.scan(c, branch)
    assurance.daily_scan(c, branch)
    c.execute('DELETE FROM review_inbox WHERE branch=?', (branch,))
    cases = rows(c, """SELECT * FROM assurance_cases WHERE branch=? AND status IN
        ('NEW','NEEDS_EVIDENCE','DISPUTED','FAILED','WAITING_FOR_REPLY','READY_FOR_REVIEW')""", (branch,))
    for case in cases:
        source = json.loads(case['source'])
        priority = 1 if case['due'] < now(c) else 2
        topic, step, evidence = case['bucket'], case['required_evidence'], case['record_id']
        if case['reason'] == 'safety escalation':
            priority, topic, step = 0, 'Safety', 'Escalate to the manager immediately'
        elif case['bucket'] == 'estimate' and not source['existing_sequence']:
            message, evidence = triage.latest(source)
            topic, step = triage.suggest(message)
        elif case['status'] in ('DISPUTED','FAILED'):
            priority = 1
        c.execute('INSERT INTO review_inbox VALUES(?,?,?,?,?,?,?)',
                  (branch,case['id'],case['revision'],priority,topic,step,evidence))
    return len(cases)


def tick(branch, timestamp=None):
    at = int(time.time()) if timestamp is None else timestamp
    with connect() as c:
        c.execute('BEGIN IMMEDIATE')
        schedule = one(c, 'SELECT * FROM review_schedule WHERE branch=? AND enabled=1 AND next_at<=?', (branch,at))
        if not schedule:
            return False
        c.execute('SAVEPOINT scan_work')
        try:
            count = collect(c, branch)
        except Exception as error:
            c.execute('ROLLBACK TO scan_work')
            failures = schedule['failures'] + 1
            delay = min(3600, 60 * 2**min(failures-1,6))
            paused = failures >= 5
            c.execute('UPDATE review_schedule SET enabled=?,failures=?,next_at=? WHERE branch=?',
                      (not paused, failures, 0 if paused else at+delay, branch))
            c.execute('INSERT INTO review_runs VALUES(?,?,?,NULL,?)',
                      (branch, at, 'paused' if paused else 'retry', type(error).__name__))
        else:
            c.execute('UPDATE review_schedule SET failures=0,next_at=? WHERE branch=?', (at+schedule['minutes']*60,branch))
            c.execute("INSERT INTO review_runs VALUES(?,?,'complete',?,NULL)", (branch,at,count))
        c.execute('RELEASE scan_work')
        c.execute("""DELETE FROM review_runs WHERE branch=? AND rowid NOT IN
            (SELECT rowid FROM review_runs WHERE branch=? ORDER BY rowid DESC LIMIT 100)""", (branch,branch))
    return True


def start():
    stop = threading.Event()

    def loop():
        while not stop.is_set():
            for branch in ('CLT','RDU'):
                try:
                    tick(branch)
                except Exception:
                    logging.exception('Office review worker could not acquire or commit work')
            stop.wait(10)
    worker = threading.Thread(target=loop, daemon=True, name='office-reviews')
    worker.start()
    return stop


def status(c, branch):
    schedule = one(c, 'SELECT * FROM review_schedule WHERE branch=?', (branch,))
    schedule['alert'] = None
    if schedule['failures'] >= 5:
        schedule['alert'] = 'Five scans failed. Review the source and re-enable the schedule after correction.'
    elif schedule['enabled'] and schedule['next_at'] < time.time() - 120:
        schedule['alert'] = 'The review is over two minutes late. Check the office process and database.'
    elif schedule['failures']:
        schedule['alert'] = 'Last scan failed. The worker will retry automatically.'
    schedule['runs'] = rows(c, 'SELECT * FROM review_runs WHERE branch=? ORDER BY rowid DESC LIMIT 5', (branch,))
    if one(c, "SELECT name FROM sqlite_master WHERE type='table' AND name='assurance_cases'"):
        schedule['items'] = rows(c, """SELECT i.*,a.record_id,a.owner,a.due FROM review_inbox i
            JOIN assurance_cases a ON a.id=i.case_id AND a.branch=i.branch AND a.revision=i.revision
            WHERE i.branch=? AND a.status NOT IN ('RESOLVED','SUPPRESSED','APPROVED_FOR_SIMULATION')
            ORDER BY i.priority,a.due,a.exposure_cents DESC,a.record_id""", (branch,))
    else:
        schedule['items'] = []
    return schedule


def register(app):
    @app.route('/api/reviews', methods=['GET','POST'])
    def schedule():
        if not app.config.get('OFFICE'):
            raise HTTPException(403, 'Named office account required')
        branch = session['branch']
        with connect() as c:
            if request.method == 'POST':
                if session['role'] not in ('owner','manager'):
                    raise HTTPException(403, 'Manager required')
                payload = request.get_json(silent=True)
                if (not isinstance(payload,dict) or payload.get('confirmed') is not True
                        or type(payload.get('enabled')) is not bool or type(payload.get('minutes')) is not int
                        or payload['minutes'] not in (15,30,60,240,1440)):
                    raise HTTPException(422, 'Confirm a supported review frequency')
                c.execute('BEGIN IMMEDIATE')
                c.execute("""UPDATE review_schedule SET enabled=?,minutes=?,next_at=?,failures=0,updated_by=?
                    WHERE branch=?""", (payload['enabled'],payload['minutes'],int(time.time()),session['username'],branch))
                from .office import audit
                audit(c, session['username'], f"Internal reviews enabled={payload['enabled']} every {payload['minutes']} min", branch)
            return status(c, branch)
