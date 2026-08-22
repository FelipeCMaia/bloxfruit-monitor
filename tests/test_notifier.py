import io
import json

import pytest

from src.notifier import NotificationError, TelegramNotifier


class _FakeResponse:
    def __init__(self, body: dict):
        self._body = json.dumps(body).encode("utf-8")

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return False


def test_telegram_notifier_requires_credentials():
    with pytest.raises(ValueError):
        TelegramNotifier("", "chat")
    with pytest.raises(ValueError):
        TelegramNotifier("token", "")


def test_telegram_notifier_sends_successfully(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["body"] = json.loads(request.data.decode("utf-8"))
        return _FakeResponse({"ok": True})

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)

    notifier = TelegramNotifier("TOKEN123", "CHAT456")
    notifier.send("ola")

    assert captured["url"] == "https://api.telegram.org/botTOKEN123/sendMessage"
    assert captured["body"] == {"chat_id": "CHAT456", "text": "ola"}


def test_telegram_notifier_raises_on_api_error(monkeypatch):
    def fake_urlopen(request, timeout):
        return _FakeResponse({"ok": False, "description": "bad request"})

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)

    notifier = TelegramNotifier("TOKEN123", "CHAT456")
    with pytest.raises(NotificationError):
        notifier.send("ola")


def test_telegram_notifier_raises_on_network_error(monkeypatch):
    import urllib.error

    def fake_urlopen(request, timeout):
        raise urllib.error.URLError("boom")

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)

    notifier = TelegramNotifier("TOKEN123", "CHAT456")
    with pytest.raises(NotificationError):
        notifier.send("ola")
