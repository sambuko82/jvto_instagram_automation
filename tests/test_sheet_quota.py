"""A Sheets quota refusal is a matter of waiting, not a lost post."""

import pytest

from jvto_instagram_automation import sheet_queue
from jvto_instagram_automation.sheet_queue import SheetQueue

QUOTA = "APIError: [429]: Quota exceeded for quota metric 'Read requests'"


def _queue(monkeypatch, bodies):
    calls, waits = [], []

    class R:
        def __init__(self, body):
            self.body = body

        def raise_for_status(self):
            pass

        def json(self):
            return self.body

    def post(*args, **kwargs):
        calls.append(kwargs['json'])
        return R(bodies[min(len(calls), len(bodies)) - 1])

    monkeypatch.setattr(sheet_queue.requests, 'post', post)
    monkeypatch.setattr(sheet_queue.time, 'sleep', waits.append)
    return SheetQueue('key', 'user', 'sheet'), calls, waits


def test_a_quota_refusal_is_retried(monkeypatch):
    queue, calls, waits = _queue(monkeypatch, [{'successful': False, 'error': QUOTA}, {'successful': True, 'data': {'ok': 1}}])

    assert queue._execute('X', {}) == {'ok': 1}
    assert len(calls) == 2 and len(waits) == 1


def test_a_lasting_quota_refusal_still_fails(monkeypatch):
    queue, calls, _ = _queue(monkeypatch, [{'successful': False, 'error': QUOTA}])

    with pytest.raises(RuntimeError, match='429'):
        queue._execute('X', {})
    assert len(calls) == 1 + len(sheet_queue.QUOTA_RETRY_SECONDS)


def test_other_failures_are_not_retried(monkeypatch):
    queue, calls, _ = _queue(monkeypatch, [{'successful': False, 'error': 'no permission'}])

    with pytest.raises(RuntimeError, match='no permission'):
        queue._execute('X', {})
    assert len(calls) == 1
