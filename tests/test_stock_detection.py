from src.main import diff_stock


def test_diff_stock_detects_added_fruit():
    added, removed = diff_stock(["Rocket", "Smoke"], ["Rocket", "Smoke", "Kitsune"])
    assert added == ["Kitsune"]
    assert removed == []


def test_diff_stock_detects_removed_fruit():
    added, removed = diff_stock(
        ["Rocket", "Smoke", "Dark"], ["Rocket", "Smoke", "Kitsune"]
    )
    assert added == ["Kitsune"]
    assert removed == ["Dark"]


def test_diff_stock_no_changes():
    added, removed = diff_stock(["Rocket", "Smoke"], ["Rocket", "Smoke"])
    assert added == []
    assert removed == []


def test_diff_stock_is_case_insensitive():
    added, removed = diff_stock(["kitsune"], ["Kitsune"])
    assert added == []
    assert removed == []


def test_diff_stock_empty_previous():
    added, removed = diff_stock([], ["Rocket", "Smoke"])
    assert added == ["Rocket", "Smoke"]
    assert removed == []
