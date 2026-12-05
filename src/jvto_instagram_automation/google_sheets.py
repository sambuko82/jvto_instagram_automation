"""Google Sheets with JVTO's own service account, so the quota is not shared."""
from __future__ import annotations

import json
from typing import Any
from urllib.parse import quote

API = 'https://sheets.googleapis.com/v4/spreadsheets/'


class GoogleSheets:
    def __init__(self, credentials_json: str, session: Any = None) -> None:
        if session is None:
            from google.auth.transport.requests import AuthorizedSession
            from google.oauth2 import service_account

            credentials = service_account.Credentials.from_service_account_info(
                json.loads(credentials_json),
                scopes=['https://www.googleapis.com/auth/spreadsheets'],
            )
            session = AuthorizedSession(credentials)
        self._session = session

    def read(self, spreadsheet_id: str, cell_range: str) -> list[list[Any]]:
        response = self._session.get(self._url(spreadsheet_id, cell_range), timeout=60)
        return self._body('read', response).get('values', [])

    def write(self, spreadsheet_id: str, cell_range: str, values: list[list[Any]]) -> None:
        response = self._session.put(
            self._url(spreadsheet_id, cell_range),
            params={'valueInputOption': 'RAW'},
            json={'values': values},
            timeout=60,
        )
        self._body('write', response)

    @staticmethod
    def _url(spreadsheet_id: str, cell_range: str) -> str:
        return f"{API}{spreadsheet_id}/values/{quote(cell_range, safe='!:')}"

    @staticmethod
    def _body(operation: str, response: Any) -> dict[str, Any]:
        # The status is spelled "[429]" the way Composio spells it, so one
        # quota check covers both routes.
        if response.status_code >= 400:
            raise RuntimeError(f'Google Sheets {operation} failed [{response.status_code}]: {response.text[:300]}')
        return response.json()
