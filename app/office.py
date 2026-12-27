"""Named users and revocable sessions for one isolated fictional office process."""
import re
import secrets
import time

from flask import request, session
from werkzeug.security import check_password_hash, generate_password_hash

from .db import connect, one, rows
from .http_local import HTTPException

METHOD = 'pbkdf2:sha256:600000'
ROLES = ('owner', 'manager', 'advisor')


def initialize(c, tenant):
    from . import reviews
    c.execute("INSERT INTO meta VALUES('office',?)", (tenant,))
    c.execute("""CREATE TABLE office_users(
        username TEXT PRIMARY KEY, branch TEXT, role TEXT, password TEXT,
        enabled INTEGER, failures INTEGER DEFAULT 0, locked_until INTEGER DEFAULT 0)""")
    c.execute("""CREATE TABLE office_sessions(
        id TEXT PRIMARY KEY, username TEXT REFERENCES office_users, expires INTEGER)""")
    c.execute("""CREATE TABLE office_audit(
        at INTEGER, actor TEXT, action TEXT, branch TEXT)""")
    reviews.initialize(c)


def audit(c, actor, action, branch):
    c.execute('INSERT INTO office_audit VALUES(?,?,?,?)', (int(time.time()), actor, action, branch))


def account(c, username, branch, role, password):
    if not re.fullmatch('[a-z][a-z0-9_.-]{1,39}', username) or branch not in ('CLT', 'RDU') or role not in ROLES:
        raise ValueError('Invalid username, branch or role')
    if not 14 <= len(password) <= 128 or not password.strip():
        raise ValueError('Use a passphrase of 14 to 128 characters')
    hashed = generate_password_hash(password, method=METHOD)
    c.execute('DELETE FROM office_sessions WHERE username=?', (username,))
    c.execute('INSERT OR REPLACE INTO office_users VALUES(?,?,?,?,1,0,0)', (username, branch, role, hashed))
    audit(c, username, 'account provisioned or rotated', branch)


def disable(c, username):
    user = one(c, 'SELECT branch FROM office_users WHERE username=?', (username,))
    if not user:
        raise ValueError('Unknown account')
    c.execute('UPDATE office_users SET enabled=0 WHERE username=?', (username,))
    c.execute('DELETE FROM office_sessions WHERE username=?', (username,))
    audit(c, username, 'account disabled', user['branch'])


def identity(tenant):
    if tenant and session.get('tenant') == tenant:
        with connect() as c:
            return one(c, """SELECT u.username,u.branch,u.role FROM office_users u
                JOIN office_sessions s ON u.username=s.username
                WHERE s.id=? AND s.expires>? AND u.enabled=1
                AND EXISTS(SELECT 1 FROM meta WHERE key='office' AND value=?)""",
                (session.get('sid'), int(time.time()), tenant))


def register(app):
    with connect() as c:
        marker = one(c, "SELECT value FROM meta WHERE key='office'")
    if marker:
        app.config.update(OFFICE=marker['value'], SESSION_COOKIE_NAME='office_' + marker['value'])

    @app.before_request
    def protect():
        tenant = app.config.get('OFFICE')
        if not tenant:
            return
        if request.host.split(':')[0] not in ('localhost', '127.0.0.1'):
            raise HTTPException(403, 'Loopback only')
        if request.method == 'POST':
            if request.headers.get('Origin', request.host_url.rstrip('/')) != request.host_url.rstrip('/') or not request.is_json:
                raise HTTPException(403, 'Same-origin JSON required')
        if not request.path.startswith('/api/') or request.path in ('/api/access','/api/login','/api/health'):
            return
        if request.path == '/api/session':
            raise HTTPException(403, 'Use your office account')
        user = identity(tenant)
        if not user:
            session.clear()
            raise HTTPException(401, 'Sign in to this office')
        session.update(user)
        if request.method == 'POST' and not secrets.compare_digest(
                request.headers.get('X-Office-CSRF','').encode(), session['csrf'].encode()):
            raise HTTPException(403, 'Refresh the office session')
        if request.path.startswith('/api/crm/') and user['role'] == 'advisor':
            raise HTTPException(403, 'Manager required')
        if request.path not in ('/api/controls','/api/controls/revoke','/api/logout','/api/workspace','/api/dashboard','/api/reviews','/api/assurance') and not request.path.startswith(('/api/assurance/', '/api/crm/')):
            raise HTTPException(403, 'Unavailable in an office workspace')

    @app.after_request
    def privacy(response):
        if app.config.get('OFFICE'):
            response.headers['Cache-Control'] = 'no-store'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['Content-Security-Policy'] = "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
        return response

    @app.get('/api/access')
    def access():
        tenant = app.config.get('OFFICE')
        user = identity(tenant)
        return dict(office=tenant, user=user, csrf=session.get('csrf') if user else None)

    @app.get('/api/controls')
    def controls():
        if not app.config.get('OFFICE') or session['role'] != 'owner':
            raise HTTPException(403, 'Office owner required')
        branch = session['branch']
        with connect() as c:
            accounts = rows(c, '''SELECT u.username,u.role,u.enabled,u.locked_until,count(s.id) AS sessions
                FROM office_users u LEFT JOIN office_sessions s ON s.username=u.username AND s.expires>?
                WHERE u.branch=? GROUP BY u.username ORDER BY u.username''', (int(time.time()),branch))
            events = rows(c, '''SELECT at,actor,action,branch FROM office_audit
                WHERE branch=? ORDER BY rowid DESC LIMIT 20''', (branch,))
            return dict(accounts=accounts, events=events)

    @app.post('/api/controls/revoke')
    def revoke():
        if not app.config.get('OFFICE') or session['role'] != 'owner':
            raise HTTPException(403, 'Office owner required')
        body = request.get_json(silent=True)
        if not isinstance(body,dict) or body.get('confirmed') is not True or not isinstance(body.get('username'),str):
            raise HTTPException(422, 'Confirm account sign-out')
        branch, name = session['branch'], body['username']
        with connect() as c:
            c.execute('BEGIN IMMEDIATE')
            if not one(c,'SELECT 1 FROM office_users WHERE username=? AND branch=?',(name,branch)):
                raise HTTPException(404, 'Unknown office user')
            c.execute('DELETE FROM office_sessions WHERE username=?', (name,))
            audit(c, session['username'], 'Signed out all sessions for '+name, branch)
        if name == session['username']:
            session.clear()
        return dict(revoked=True)

    @app.post('/api/login')
    def login():
        tenant = app.config.get('OFFICE')
        if not tenant:
            raise HTTPException(403, 'Office sign-in unavailable')
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or set(body) != {'username','password'}:
            raise HTTPException(422, 'Enter username and password')
        name, password = body['username'], body['password']
        if not isinstance(name, str) or len(name)>40 or not isinstance(password, str) or len(password)>128:
            raise HTTPException(422, 'Invalid credentials')
        now = int(time.time())
        with connect() as c:
            user = one(c, 'SELECT * FROM office_users WHERE username=?', (name,))
            if user and user['locked_until'] > now:
                raise HTTPException(429, 'Temporarily locked. Retry after five minutes.')
            valid = check_password_hash(user['password'], password) if user else False
            c.execute('BEGIN IMMEDIATE')
            current = one(c, 'SELECT * FROM office_users WHERE username=?', (name,))
            if not current or not current['enabled'] or not valid or current['password'] != user['password'] or current['locked_until'] > now:
                if current and current['enabled'] and current['locked_until'] <= now:
                    attempts = current['failures'] + 1
                    c.execute('UPDATE office_users SET failures=?,locked_until=? WHERE username=?',
                              (attempts % 5, now+300 if attempts >= 5 else 0, name))
                    audit(c, name, 'sign-in denied', current['branch'])
                return {'detail':'Sign-in failed'}, 401
            c.execute('UPDATE office_users SET failures=0,locked_until=0 WHERE username=?', (name,))
            c.execute('DELETE FROM office_sessions WHERE expires<=? OR id=?', (now, session.get('sid')))
            session.clear()
            session.update(tenant=tenant, sid=secrets.token_urlsafe(), csrf=secrets.token_urlsafe(),
                           username=name, branch=current['branch'], role=current['role'])
            c.execute('INSERT INTO office_sessions VALUES(?,?,?)', (session['sid'],name,now+8*3600))
            audit(c, name, 'sign-in', current['branch'])
        return access()

    @app.post('/api/logout')
    def logout():
        if app.config.get('OFFICE'):
            with connect() as c:
                c.execute('DELETE FROM office_sessions WHERE id=?', (session['sid'],))
                audit(c, session['username'], 'sign-out', session['branch'])
        session.clear()
        return {'message':'Signed out'}
