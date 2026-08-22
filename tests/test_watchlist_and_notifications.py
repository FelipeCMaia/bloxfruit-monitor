from src import config
from src.main import run_check
from src.stock_provider import StockPage


class FakeNotifier:
    def __init__(self):
        self.messages = []

    def send(self, message):
        self.messages.append(message)


def _fake_page(current_line: str, revision_id: int = 1) -> StockPage:
    wikitext = f"{{{{Stock/Main\n|Current = {current_line}\n}}}}"
    return StockPage(
        wikitext=wikitext, revision_id=revision_id, timestamp="2026-08-22T00:00:00Z"
    )


def test_watchlist_fruit_triggers_single_notification(monkeypatch, tmp_path):
    state_path = tmp_path / "state.json"
    monkeypatch.setattr(config, "WATCHLIST", {"Kitsune"})
    monkeypatch.setattr(
        "src.main.fetch_stock_page", lambda: _fake_page("Rocket, Smoke, Kitsune")
    )

    notifier = FakeNotifier()
    run_check(notifier=notifier, state_path=state_path)

    assert len(notifier.messages) == 1
    assert "Kitsune" in notifier.messages[0]


def test_fruit_outside_watchlist_does_not_notify(monkeypatch, tmp_path):
    state_path = tmp_path / "state.json"
    monkeypatch.setattr(config, "WATCHLIST", {"Kitsune"})
    monkeypatch.setattr(
        "src.main.fetch_stock_page", lambda: _fake_page("Rocket, Smoke")
    )

    notifier = FakeNotifier()
    run_check(notifier=notifier, state_path=state_path)

    assert notifier.messages == []


def test_same_stock_does_not_notify_twice(monkeypatch, tmp_path):
    state_path = tmp_path / "state.json"
    monkeypatch.setattr(config, "WATCHLIST", {"Kitsune"})
    monkeypatch.setattr(
        "src.main.fetch_stock_page", lambda: _fake_page("Rocket, Smoke, Kitsune")
    )

    first = FakeNotifier()
    run_check(notifier=first, state_path=state_path)
    assert len(first.messages) == 1

    second = FakeNotifier()
    run_check(notifier=second, state_path=state_path)
    assert len(second.messages) == 0


def test_adding_fruit_to_watchlist_notifies_even_if_stock_unchanged(
    monkeypatch, tmp_path
):
    state_path = tmp_path / "state.json"

    monkeypatch.setattr(config, "WATCHLIST", {"Dragon"})
    monkeypatch.setattr(
        "src.main.fetch_stock_page", lambda: _fake_page("Rocket, Smoke, Kitsune")
    )
    first = FakeNotifier()
    run_check(notifier=first, state_path=state_path)
    assert first.messages == []

    monkeypatch.setattr(config, "WATCHLIST", {"Dragon", "Kitsune"})
    monkeypatch.setattr(
        "src.main.fetch_stock_page", lambda: _fake_page("Rocket, Smoke, Kitsune")
    )
    second = FakeNotifier()
    run_check(notifier=second, state_path=state_path)

    assert len(second.messages) == 1
    assert "Kitsune" in second.messages[0]


def test_fruit_leaving_and_returning_notifies_again(monkeypatch, tmp_path):
    state_path = tmp_path / "state.json"
    monkeypatch.setattr(config, "WATCHLIST", {"Kitsune"})

    monkeypatch.setattr(
        "src.main.fetch_stock_page", lambda: _fake_page("Rocket, Smoke, Kitsune")
    )
    run_check(notifier=FakeNotifier(), state_path=state_path)

    monkeypatch.setattr(
        "src.main.fetch_stock_page", lambda: _fake_page("Rocket, Smoke")
    )
    run_check(notifier=FakeNotifier(), state_path=state_path)

    monkeypatch.setattr(
        "src.main.fetch_stock_page", lambda: _fake_page("Rocket, Smoke, Kitsune")
    )
    third = FakeNotifier()
    run_check(notifier=third, state_path=state_path)
    assert len(third.messages) == 1
