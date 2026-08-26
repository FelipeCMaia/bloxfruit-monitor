from src import config
from src.main import run_check
from src.stock_provider import StockPage


class FakeNotifier:
    def __init__(self):
        self.messages = []

    def send(self, message):
        self.messages.append(message)


def _fake_page(normal_line: str, mirage_line: str = "") -> StockPage:
    normal = [name.strip() for name in normal_line.split(",") if name.strip()]
    mirage = [name.strip() for name in mirage_line.split(",") if name.strip()]
    return StockPage(
        normal=normal,
        mirage=mirage,
        normal_resets_at=1,
        mirage_resets_at=1,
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


def test_fruit_only_in_mirage_dealer_triggers_notification(monkeypatch, tmp_path):
    state_path = tmp_path / "state.json"
    monkeypatch.setattr(config, "WATCHLIST", {"Buddha"})
    monkeypatch.setattr(
        "src.main.fetch_stock_page",
        lambda: _fake_page("Rocket, Smoke", "Blade, Buddha"),
    )

    notifier = FakeNotifier()
    run_check(notifier=notifier, state_path=state_path)

    assert len(notifier.messages) == 1
    assert "Buddha" in notifier.messages[0]
    assert "Mirage" in notifier.messages[0]


def test_fruit_in_both_dealers_is_not_duplicated_in_stock_list(monkeypatch, tmp_path):
    state_path = tmp_path / "state.json"
    monkeypatch.setattr(config, "WATCHLIST", {"Rocket"})
    monkeypatch.setattr(
        "src.main.fetch_stock_page",
        lambda: _fake_page("Rocket, Smoke", "Rocket, Blade"),
    )

    notifier = FakeNotifier()
    run_check(notifier=notifier, state_path=state_path)

    assert len(notifier.messages) == 1
    assert notifier.messages[0].count("Rocket") == 2
