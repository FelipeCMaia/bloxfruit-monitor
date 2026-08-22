import pytest

from src.parser import StockParseError, extract_current_stock, normalize


def test_extract_current_stock_multiple_fruits():
    wikitext = (
        "{{Stock/Main\n"
        "|Current = Blade, Flame, Eagle\n"
        "|Last    = Rocket, Spin\n"
        "|Before  = Rocket\n"
        "}}\n"
        "==Notes==\n"
    )
    assert extract_current_stock(wikitext) == ["Blade", "Flame", "Eagle"]


def test_extract_current_stock_single_fruit():
    wikitext = "{{Stock/Main\n|Current = Buddha\n|Last = Ghost\n}}"
    assert extract_current_stock(wikitext) == ["Buddha"]


def test_extract_current_stock_ignores_other_blocks():
    wikitext = (
        "|Last = Should, Not, Appear\n"
        "|Current = Kitsune, Dragon\n"
        "|Before = Also, Ignored\n"
    )
    assert extract_current_stock(wikitext) == ["Kitsune", "Dragon"]


def test_extract_current_stock_handles_missing_space_after_comma():
    wikitext = "|Current = Rocket, Spin, Blade,Light\n"
    assert extract_current_stock(wikitext) == ["Rocket", "Spin", "Blade", "Light"]


def test_extract_current_stock_handles_trailing_comma():
    wikitext = "|Current = Blade, Spring, Smoke, Dark, Diamond,\n"
    assert extract_current_stock(wikitext) == [
        "Blade",
        "Spring",
        "Smoke",
        "Dark",
        "Diamond",
    ]


def test_extract_current_stock_removes_duplicates():
    wikitext = "|Current = Kitsune, kitsune, Dragon\n"
    assert extract_current_stock(wikitext) == ["Kitsune", "Dragon"]


def test_extract_current_stock_raises_when_block_missing():
    with pytest.raises(StockParseError):
        extract_current_stock("sem bloco de stock aqui")


def test_normalize_strips_and_lowercases():
    assert normalize("  Kitsune  ") == "kitsune"
