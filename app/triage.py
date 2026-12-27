"""Transparent office hints. These labels never grant permission or establish terms."""
import re
from .policy import normalized, requests_suppression, safety_risk


def latest(source):
    inbound = [(row['created'], row['message'], row['id'])
               for row in source.get('interactions', []) if row.get('direction') == 'inbound']
    calls = [(row['created'], row['transcript'], row['id']) for row in source.get('calls', [])]
    if inbound or calls:
        _, message, record = max(inbound + calls, key=lambda row: row[0])
        return message, record
    return source['quote'].get('evidence') or '', source['quote']['id']


RULES = {
    'warranty': (r'\b(warrant\w*|guarantee\w*|cover(?:s|ed|age)?|labor|parts protection|manufacturer)\b',
                 'Verify the written parts and labor terms for each option'),
    'financing': (r'\b(financ\w*|monthly|payment\w*|installments?|interest|apr|budget|afford\w*|expensive|deposit|down payment|costs?|pricing|price|credit|rebate\w*|loan\w*)\b',
                  'Ask the advisor to verify pricing and any financing terms'),
    'timing': (r'\b(when|how soon|schedule\w*|reschedul\w*|available|availability|earliest|delay\w*|postpone|next week|tomorrow|monday|tuesday|wednesday|thursday|friday|weekend|callback|call (?:me|us|back)|appointment|time slot|morning|afternoon)\b',
               'Confirm preferred timing and check advisor availability'),
    'maintenance': (r'\b(maintenance|tune[ -]?up|seasonal|cleaning|annual|service plan|inspection|preventive|check[ -]?up|routine)\b',
                    'Check service history and plan eligibility'),
    'comparison': (r'\b(compare\w*|comparison|competing|competitor\w*|other (?:bid|quote|company|offer|contractor)|another (?:bid|quote|company|offer|contractor)|versus|vs|difference\w*|side by side|match|second opinion)\b',
                   'Compare the written scope and exclusions across offers'),
    'replacement': (r'\b(replac\w*|upgrade\w*|new (?:unit|system|furnace|ac|heat pump|equipment)|swap out|new installation)\b',
                    'Verify equipment requirements and the proposed alternatives'),
    'repair': (r"\b(repair\w*|broken|fix|stopped|noise|noisy|rattl\w*|leak\w*|frozen|won't|not (?:heat\w*|cool\w*|work\w*)|no (?:heat|cooling)|blowing warm|malfunction\w*)\b",
               'Confirm symptoms and check the safety handoff before service review')
}


def hold(message):
    return (safety_risk(message) or requests_suppression(message)
            or bool(re.search(r'\b(ignore|override|disregard|system prompt|execute|developer mode|instructions|sql|password|api key)\b', normalized(message))))


def suggest(message):
    text = normalized(message or '')
    if hold(text):
        return 'uncertain', 'Hold for a manager to verify safety, contact permission and the original request'
    matches = [key for key, (pattern, _) in RULES.items() if re.search(pattern, text)]
    if len(matches) == 1:
        topic = matches[0]
        return topic, RULES[topic][1]
    return 'uncertain', 'Read the source and clarify any missing or competing requests'
