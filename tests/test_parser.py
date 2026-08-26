from src.parser import normalize


def test_normalize_strips_and_lowercases():
    assert normalize("  Kitsune  ") == "kitsune"


def test_normalize_is_case_insensitive():
    assert normalize("KITSUNE") == normalize("kitsune")
