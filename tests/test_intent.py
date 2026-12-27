"""Development examples for intent and provenance. No evaluation corpus imports."""
import pytest
from app import agents, triage


@pytest.mark.parametrize("message,topic", [
    ("Could you spread the balance over 18 months?", "financing"),
    ("The ductless head drips onto my desk.", "repair"),
    ("Put a whole new central system in our house.", "replacement"),
    ("What is excluded under the parts plan?", "warranty"),
    ("Could the crew arrive before dawn?", "timing"),
    ("I need a line by line of two proposals.", "comparison"),
    ("Can I renew our seasonal checkups?", "maintenance"),
    ("I'm referring to the last bit.", "uncertain"),
])
def test_domain_cues(message, topic):
    assert triage.suggest(message)[0] == topic


def test_policy_keeps_model_decision_for_audit(monkeypatch):
    monkeypatch.setattr(agents, '_generate', lambda prompt, ids: dict(
        category='maintenance', evidence=ids, uncertainty='low', action='suggest_callback'))
    ctx = dict(quote={'id':'Q'},options=[],verified_facts=None,interactions=[],source_ids=['Q'])
    result = agents.analyze(ctx, 'Remove me from this mailing list')
    assert result['model_category'] == 'maintenance'
    assert result['category'] == 'uncertain'
    assert result['action'] == 'request_human_review'
    assert result['category_source'] == 'policy hold'


def test_no_guess_from_prefix(monkeypatch):
    ctx = dict(quote={'id':'Q'},options=[],verified_facts=None,source_ids=['Q','old','new'],
               interactions=[dict(id=key, direction='inbound', message='x' * 3000 + key)
                             for key in ('old','new')])
    result = agents.analyze(ctx, 'x' * 3000 + 'new')
    assert result['evidence'] == ['new']
    assert result['category_source'] == 'policy hold'

