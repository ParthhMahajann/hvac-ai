"""Branch-scoped local outreach permissions, advisor capacity and delivery attempts."""
from datetime import timedelta
import re
import uuid

from .db import dt, insert, now, one, rows, stamp

PURPOSES = {'recovery':'estimate', 'reminder':'estimate', 'retention':'renewal',
            'review':'feedback', 'collection':'collections'}
CHANNELS = ('email', 'sms')
MAX_ATTEMPTS = 3


def migrate_outreach(c):
    c.execute('''CREATE TABLE IF NOT EXISTS contact_permissions (
        customer TEXT REFERENCES customers(id), channel TEXT, purpose TEXT,
        allowed INTEGER NOT NULL, recipient TEXT NOT NULL, source TEXT NOT NULL,
        recorded_at TEXT NOT NULL, PRIMARY KEY(customer,channel,purpose))''')
    c.execute('''CREATE TABLE IF NOT EXISTS advisor_capacity (
        advisor TEXT PRIMARY KEY REFERENCES staff(id), enabled INTEGER NOT NULL,
        daily_limit INTEGER NOT NULL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS outreach_deliveries (
        task TEXT PRIMARY KEY REFERENCES tasks(id), branch TEXT NOT NULL,
        channel TEXT NOT NULL, purpose TEXT NOT NULL, recipient TEXT NOT NULL,
        draft TEXT NOT NULL, approved_by TEXT NOT NULL, approved_at TEXT NOT NULL,
        advisor TEXT NOT NULL REFERENCES staff(id), attempts INTEGER NOT NULL DEFAULT 0,
        next_attempt TEXT, last_reason TEXT, sent_at TEXT)''')
    c.execute('CREATE INDEX IF NOT EXISTS ix_outreach_advisor_date ON outreach_deliveries(advisor,sent_at)')
    c.execute('''CREATE TABLE IF NOT EXISTS simulated_delivery_faults (
        task TEXT PRIMARY KEY REFERENCES tasks(id), remaining INTEGER NOT NULL)''')
    c.execute('''INSERT OR IGNORE INTO advisor_capacity(advisor,enabled,daily_limit)
                 SELECT id,1,12 FROM staff WHERE role='advisor' ''')
    # Explicit fixture permissions. Legacy or newly imported generic consent is not a grant.
    for purpose in set(PURPOSES.values()):
        c.execute('''INSERT OR IGNORE INTO contact_permissions
                     SELECT id,'email',?,1,email,'fictional seed',? FROM customers
                     WHERE consent=1 AND optout=0 AND id GLOB 'C[0-9][0-9][0-9][0-9]'
                     AND email='household'||CAST(substr(id,2) AS INTEGER)||'@example.test' ''',(purpose,now(c)))


def recipient_for(customer, channel):
    if channel=='email':
        address=customer.get('email') or ''
        return address if re.fullmatch(r'[^@\s]+@[^@\s]+\.test',address,re.I) else ''
    if channel=='sms':
        phone=customer.get('phone') or ''
        return phone if re.fullmatch(r'\d{3}-555-01\d{2}',phone) else ''
    return ''


def permission(c, customer, channel, purpose):
    recipient=recipient_for(customer,channel)
    if not recipient or customer['optout'] or not customer['consent']:
        return ''
    granted=one(c,'''SELECT allowed FROM contact_permissions
                     WHERE customer=? AND channel=? AND purpose=? AND recipient=?''',
                (customer['id'],channel,purpose,recipient))
    return recipient if granted and granted['allowed'] else ''


def record_permission(c, customer, channel, purpose, allowed, source):
    if channel not in CHANNELS or purpose not in PURPOSES.values() or type(allowed) is not bool:
        raise ValueError('Use a supported channel, purpose and explicit boolean permission')
    recipient=recipient_for(customer,channel)
    if allowed and not recipient:
        raise ValueError('The channel requires a fictional contact address')
    c.execute('''INSERT INTO contact_permissions VALUES (?,?,?,?,?,?,?)
                 ON CONFLICT(customer,channel,purpose) DO UPDATE SET allowed=excluded.allowed,
                 recipient=excluded.recipient,source=excluded.source,recorded_at=excluded.recorded_at''',
              (customer['id'],channel,purpose,int(allowed),recipient,source,now(c)))
    if not allowed:
        c.execute('''UPDATE outreach_deliveries SET next_attempt=NULL,last_reason='Permission revoked'
                     WHERE channel=? AND purpose=? AND task IN
                       (SELECT id FROM tasks WHERE customer=? AND status='retry_pending')''',
                  (channel,purpose,customer['id']))
        c.execute('''UPDATE tasks SET status='blocked' WHERE customer=? AND status='retry_pending'
                     AND id IN (SELECT task FROM outreach_deliveries WHERE channel=? AND purpose=?)''',
                  (customer['id'],channel,purpose))


def capacity(c, branch, date):
    return rows(c,'''SELECT s.id,s.name,coalesce(a.enabled,0) AS enabled,
        coalesce(a.daily_limit,0) AS daily_limit,count(d.task) AS used
        FROM staff s LEFT JOIN advisor_capacity a ON a.advisor=s.id
        LEFT JOIN outreach_deliveries d ON d.advisor=s.id AND substr(d.sent_at,1,10)=?
        WHERE s.branch=? AND s.role='advisor' GROUP BY s.id ORDER BY s.id''',(date[:10],branch))


def available_advisor(c, branch, assigned=None):
    return next((a['id'] for a in capacity(c,branch,now(c))
                 if (not assigned or assigned==a['id']) and a['enabled'] and a['used']<a['daily_limit']),None)


class TransientDeliveryError(Exception):
    """A local simulated delivery failed before the transaction committed."""


def record_delivery(c, task, delivery):
    insert(c,'interactions',id='OUT-'+task['id'],customer=task['customer'],created=now(c),
           channel=delivery['channel'],direction='outbound',message=delivery['draft'],status='simulated')


def attempt(c, task, delivery):
    """The interaction, counted capacity and task transition share a transaction."""
    count=delivery['attempts']+1
    fault=one(c,'SELECT remaining FROM simulated_delivery_faults WHERE task=?',(task['id'],))
    if fault and fault['remaining']:
        c.execute('UPDATE simulated_delivery_faults SET remaining=remaining-1 WHERE task=?',(task['id'],))
    c.execute('SAVEPOINT local_delivery')
    try:
        if fault and fault['remaining']:
            raise TransientDeliveryError('Requested local simulator failure')
        record_delivery(c,task,delivery)
    except TransientDeliveryError:
        c.execute('ROLLBACK TO local_delivery')
        status='retry_pending' if count<MAX_ATTEMPTS else 'failed'
        next_attempt=stamp(dt(now(c))+timedelta(minutes=5*count)) if status=='retry_pending' else None
        c.execute('UPDATE outreach_deliveries SET attempts=?,next_attempt=?,last_reason=? WHERE task=?',
                  (count,next_attempt,'Simulated provider temporary failure',task['id']))
    else:
        status='sent'
        c.execute('UPDATE outreach_deliveries SET attempts=?,next_attempt=NULL,last_reason=NULL,sent_at=? WHERE task=?',
                  (count,now(c),task['id']))
    finally:
        c.execute('RELEASE local_delivery')
    c.execute('UPDATE tasks SET status=? WHERE id=?',(status,task['id']))
    insert(c,'audit',id='A-'+uuid.uuid4().hex,customer=task['customer'],created=now(c),
           actor=delivery['approved_by'],action='simulated_send',status=status,
           detail=f"{task['id']} · {delivery['channel']} · {delivery['purpose']} · attempt {count}")
    return status
