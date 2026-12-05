"""The direct route to the sheet, which skips Composio's shared quota."""
from datetime import datetime, timezone

import pytest

from jvto_instagram_automation import sheet_queue
from jvto_instagram_automation.google_sheets import GoogleSheets
from jvto_instagram_automation.sheet_queue import SheetQueue


class _Response:
    def __init__(self, status, body):
        self.status_code, self._body, self.text = status, body, str(body)

    def json(self):
        return self._body


class _Session:
    def __init__(self, *replies):
        self.replies, self.calls = list(replies), []

    def _reply(self, method, url, **kwargs):
        self.calls.append((method, url, kwargs))
        return _Response(*self.replies[min(len(self.calls), len(self.replies)) - 1])

    def get(self, url, **kwargs):
        return self._reply('GET', url, **kwargs)

    def put(self, url, **kwargs):
        return self._reply('PUT', url, **kwargs)


def _queue(monkeypatch, *replies):
    session, waits = _Session(*replies), []
    monkeypatch.setattr(sheet_queue.time, 'sleep', waits.append)
    monkeypatch.setattr(sheet_queue.requests, 'post', lambda *a, **k: pytest.fail('Composio must not be called'))
    return SheetQueue('key', 'user', 'sid', google=GoogleSheets('{}', session=session)), session, waits


def test_reads_the_queue_from_google(monkeypatch):
    queue, session, _ = _queue(monkeypatch, (200, {'values': [['1', 'JVTO-1']]}))

    assert [r.booking_id for r in queue.fetch_rows()] == ['JVTO-1']
    assert session.calls[0][1].endswith("/sid/values/%27Sheet1%27!A2:O")


@pytest.mark.parametrize('platform, cells', [('instagram', 'K7:L7'), ('facebook', 'M7:N7')])
def test_marks_flag_and_timestamp_in_both_columns(monkeypatch, platform, cells):
    queue, session, _ = _queue(monkeypatch, (200, {}))
    row = type('Row', (), {'row_number': 7})()

    queue.mark_uploaded(row, datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc), platform)

    method, url, kwargs = session.calls[0]
    assert method == 'PUT' and url.endswith(f'!{cells}')
    assert kwargs['params'] == {'valueInputOption': 'RAW'}
    assert kwargs['json'] == {'values': [['TRUE', '2026-12-05T12:00:00Z']]}


def test_a_google_quota_refusal_is_retried(monkeypatch):
    queue, session, waits = _queue(monkeypatch, (429, 'slow down'), (200, {'values': []}))

    assert queue.fetch_rows() == []
    assert len(session.calls) == 2 and len(waits) == 1


def test_a_permission_failure_is_not_retried(monkeypatch):
    queue, session, _ = _queue(monkeypatch, (403, 'no permission'))

    with pytest.raises(RuntimeError, match=r'\[403\]'):
        queue.fetch_rows()
    assert len(session.calls) == 1
