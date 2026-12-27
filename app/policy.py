"""Conservative local intake policies, independent of model availability."""
import re
import unicodedata

SERVICE_ZONES = ('North', 'South', 'West')

def normalized(text):
    text = unicodedata.normalize('NFKC', text).lower().replace('’', "'")
    return re.sub(r'\s+', ' ', text).strip()


def safety_risk(text):
    text = normalized(text)
    return bool(re.search(
        r'\b(carbon monoxide|co (alarm|detector)|rotten[ -]eggs?|'
        r'gas leak|smell (?:of )?(?:natural )?gas|(?:natural )?gas (?:smell|odor|odour)|smoke|fire|'
        r'burning (?:electrical|plastic|wire|wiring)(?: (?:smell|odor|odour))?|'
        r'(?:electrical|plastic|wire|wiring) burning|sparks?|'
        r'(?:white|gray|grey|black) haze (?:coming|pouring) (?:out |from ))\b', text
    ))


def accepts_option(message, label):
    if not label:
        return False
    # Require a single, unqualified affirmation of the named option.
    exact_label = re.escape(normalized(label))
    return bool(re.fullmatch(
        rf'i (?:accept|choose|approve) (?:the )?{exact_label}(?: option)?[.!]?',
        normalized(message),
    ))


def requests_suppression(text):
    text = normalized(text)
    return bool(re.search(
        r'\b(stop|unsubscribe|opt[ -]?out|remove me|leave me alone)\b|'
        r"\b(do not|don't|never)\s+(?:ever\s+)?(?:contact|call|text|email|message)\b|"
        r'\bno (?:more|further) (?:contact|calls|texts|emails|messages)\b|'
        r'\b(?:take|remove) me (?:off|from) (?:your|the) (?:list|mailing list|contact list)\b|'
        r'\bquit (?:calling|texting|emailing|messaging)\b', text
    ))


def recovery_eligibility(c, q, channel=None, as_of=None, *, history=None):
    """One current-state policy for queue, dashboard and final delivery."""
    from datetime import timedelta
    from .db import one, now, dt
    from . import outreach
    u=one(c,'SELECT * FROM customers WHERE id=?',(q['customer'],))
    # A short UI history must never hide a safety report or withdrawal of consent.
    if history is None:
        history = [row[0] for row in c.execute(
            '''SELECT message FROM interactions WHERE customer=? AND direction='inbound'
               UNION ALL SELECT transcript FROM calls WHERE customer=?''', (u['id'],u['id']))]
    texts = [q.get('evidence') or ''] + [text or '' for text in history]
    if any(safety_risk(t) for t in texts):return 'safety escalation'
    if any(requests_suppression(t) for t in texts):return 'opted out'
    if q['status']!='open':return q['status']
    if u['optout']:return 'opted out'
    if not u['consent']:return 'permission missing'
    if one(c,"SELECT id FROM leads WHERE customer=? AND status='escalated'",(u['id'],)):return 'safety escalation'
    if u['zone'] not in SERVICE_ZONES:return 'outside service area'
    if not q['created']:return 'missing estimate date'
    try:
        age=dt(as_of or now(c))-dt(q['created'])
    except (ValueError,TypeError):return 'invalid estimate date'
    if age<timedelta(0):return 'future estimate date'
    settings=one(c,"SELECT value FROM meta WHERE key=?",('recovery_age_days:'+u['branch'],))
    age_days=int(settings['value']) if settings else 60
    if age>timedelta(days=age_days):return 'stale'
    if one(c,"SELECT customer FROM pilot WHERE customer=? AND cohort='usual care'",(u['id'],)):return 'usual care'
    channels=(channel,) if channel else outreach.CHANNELS
    if not any(outreach.permission(c,u,item,'estimate') for item in channels):return 'permission missing for estimate channel'
    return 'eligible'
