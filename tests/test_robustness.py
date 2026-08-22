import json
import urllib.error

import pytest

from src import stock_provider
from src.main import run_check
from src.state import load_state
from src.stock_provider import StockFetchError, StockPage, fetch_stock_page


class _FakeNotifier:
    def __init__(self):
        self.messages = []

    def send(self, message):
        self.messages.append(message)


def _valid_payload():
    return {
        "query": {
            "pages": {
                "17665": {
                    "revisions": [
                        {
                            "revid": 999,
                            "timestamp": "2026-08-22T00:00:00Z",
                            "slots": {
                                "main": {"*": "|Current = Kitsune, Dragon\n"}
                            },
                        }
                    ]
                }
            }
        }
    }


class _FakeResponse:
    def __init__(self, payload: dict):
        self._payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return False

    def read(self):
        return json.dumps(self._payload).encode("utf-8")


def test_fetch_retries_after_transient_network_error(monkeypatch):
    monkeypatch.setattr(stock_provider.time, "sleep", lambda seconds: None)

    calls = {"count": 0}

    def flaky_urlopen(request, timeout):
        calls["count"] += 1
        if calls["count"] < 2:
            raise urllib.error.URLError("temporary DNS failure")
        return _FakeResponse(_valid_payload())

    monkeypatch.setattr("urllib.request.urlopen", flaky_urlopen)

    page = fetch_stock_page()
    assert calls["count"] == 2
    assert page.revision_id == 999


def test_fetch_raises_after_exhausting_retries(monkeypatch):
    monkeypatch.setattr(stock_provider.time, "sleep", lambda seconds: None)

    def always_fails(request, timeout):
        raise urllib.error.URLError("boom")

    monkeypatch.setattr("urllib.request.urlopen", always_fails)

    with pytest.raises(StockFetchError):
        fetch_stock_page(max_attempts=2)


def test_fetch_reports_http_status(monkeypatch):
    monkeypatch.setattr(stock_provider.time, "sleep", lambda seconds: None)

    def rate_limited(request, timeout):
        raise urllib.error.HTTPError(
            url="https://example.com", code=429, msg="Too Many Requests", hdrs=None, fp=None
        )

    monkeypatch.setattr("urllib.request.urlopen", rate_limited)

    with pytest.raises(StockFetchError, match="HTTP 429"):
        fetch_stock_page(max_attempts=1)


def test_malformed_response_is_not_retried(monkeypatch):
    monkeypatch.setattr(stock_provider.time, "sleep", lambda seconds: None)

    calls = {"count": 0}

    def malformed(request, timeout):
        calls["count"] += 1
        return _FakeResponse({"query": {"pages": {}}})

    monkeypatch.setattr("urllib.request.urlopen", malformed)

    with pytest.raises(StockFetchError):
        fetch_stock_page()

    assert calls["count"] == 1


def test_corrupted_state_file_falls_back_to_defaults(tmp_path):
    state_path = tmp_path / "state.json"
    state_path.write_text("{not valid json", encoding="utf-8")

    state = load_state(state_path)

    assert state.last_stock == []
    assert state.notified == []


def test_empty_current_stock_does_not_overwrite_previous_state(monkeypatch, tmp_path):
    state_path = tmp_path / "state.json"

    monkeypatch.setattr(
        "src.main.fetch_stock_page",
        lambda: StockPage(
            wikitext="|Current = Rocket, Smoke\n",
            revision_id=1,
            timestamp="2026-08-22T00:00:00Z",
        ),
    )
    run_check(notifier=_FakeNotifier(), state_path=state_path)
    seeded = load_state(state_path)
    assert seeded.last_stock == ["Rocket", "Smoke"]

    monkeypatch.setattr(
        "src.main.fetch_stock_page",
        lambda: StockPage(
            wikitext="|Current = \n",
            revision_id=2,
            timestamp="2026-08-22T00:05:00Z",
        ),
    )
    run_check(notifier=_FakeNotifier(), state_path=state_path)

    after = load_state(state_path)
    assert after.last_stock == ["Rocket", "Smoke"]
    assert after.last_revision_id == 1
