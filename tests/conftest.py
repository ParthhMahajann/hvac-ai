"""Choose a disposable database before pytest imports any application module."""
import os
import tempfile
from pathlib import Path

run_dir = Path(tempfile.mkdtemp(prefix='pytest-acceptance-', dir=Path(__file__).resolve().parents[1] / 'data'))
os.environ['HVAC_DB'] = str(run_dir / 'test.db')
os.environ['HVAC_TEST'] = '1'

import pytest


@pytest.fixture(autouse=True)
def deterministic_model(monkeypatch):
    from app import agents
    from app import main
    monkeypatch.setattr(main, 'model_status', lambda: {'mode':'fallback','model':None})
    def unavailable(prompt, source_ids):
        raise OSError('Model disabled for repeatable regression tests')
    monkeypatch.setattr(agents, '_generate', unavailable)
