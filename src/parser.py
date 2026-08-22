import re

CURRENT_STOCK_PATTERN = re.compile(r"\|\s*Current\s*=\s*(.*)")


class StockParseError(Exception):
    """O bloco 'Current' nao foi encontrado no wikitext."""


def normalize(name: str) -> str:
    return name.strip().lower()


def extract_current_stock(wikitext: str) -> list[str]:
    match = CURRENT_STOCK_PATTERN.search(wikitext)
    if not match:
        raise StockParseError("Bloco 'Current' nao encontrado no wikitext.")

    raw_names = match.group(1).split(",")

    seen: set[str] = set()
    result: list[str] = []
    for raw_name in raw_names:
        name = raw_name.strip()
        if not name:
            continue
        key = normalize(name)
        if key in seen:
            continue
        seen.add(key)
        result.append(name)

    return result
