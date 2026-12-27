import json
from pathlib import Path
import requests

class _Resp:
    def __init__(self, status_code, payload, headers=None):
        self.status_code = status_code
        self._payload = payload
        self.headers = headers or {}
        self.ok = 200 <= status_code < 300

    def json(self):
        return self._payload

class MockTicketAPI:
    def __init__(self):
        seed_path = Path(__file__).resolve().parent / "data" / "tickets_seed.json"
        self.rows = json.loads(seed_path.read_text(encoding="utf-8"))
        self._seen_429 = set()
        self._seen_timeout = set()

    def get(self, page=1, per_page=50, headers=None):
        headers = headers or {}
        auth = headers.get("Authorization", "")
        if not auth.startswith("Bearer ") or len(auth.split(" ", 1)[1].strip()) == 0:
            return _Resp(401, {"error": "unauthorized"})

        if page == 3 and page not in self._seen_429:
            self._seen_429.add(page)
            return _Resp(429, {"error": "rate_limited"}, headers={"Retry-After": "0"})

        if page == 7 and page not in self._seen_timeout:
            self._seen_timeout.add(page)
            raise requests.exceptions.Timeout("simulated read timeout")

        start = (page - 1) * per_page
        end = start + per_page
        return _Resp(200, self.rows[start:end])
