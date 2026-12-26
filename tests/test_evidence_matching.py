"""Development cases for source matching, independent of held-out labels."""
import pytest
from app.agents import analyze

@pytest.mark.parametrize('direction,text,source,expected', [
    ('inbound', 'Can the advisor ring after lunch?', 'M', ['M']),
    ('outbound', 'Can the advisor ring after lunch?', 'M', ['Q']),
    ('inbound', 'An older question', 'M', ['Q']),
    ('inbound', 'Can the advisor ring after lunch?', 'OTHER', ['Q']),
])
def test_current_source_match(monkeypatch, direction, text, source, expected):
    monkeypatch.setenv('HVAC_AI_PROVIDER', 'fallback')
    context = {
        'quote': {'id': 'Q'}, 'options': [], 'verified_facts': None,
        'source_ids': ['Q', 'M'],
        'interactions': [{'id': source, 'direction': direction, 'message': text}],
    }
    proposal = analyze(context, 'Can the advisor ring after lunch?')
    assert proposal['evidence'] == expected
    assert proposal['mode'] == 'fallback'
    assert proposal['action'] == 'request_human_review'
    assert proposal['tools_executed'] == []
