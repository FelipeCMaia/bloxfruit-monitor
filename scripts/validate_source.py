"""
Fase 1 - Validacao da fonte de dados.

Pergunta a responder: conseguimos obter programaticamente e de forma
confiavel a lista exata de frutas exibida em Current Stock na Blox
Fruits Fandom?

Descoberta: a pagina eh wikitext estatico (nao HTML dinamico/JS),
editado manualmente pela comunidade atraves do template Stock/Main:

    {{Stock/Main
    |Current = Blade, Flame, Eagle
    |Last    = Rocket, Spin, Blade,Light
    |Before  = Rocket, Spin, Blade, Bomb, Smoke, Sand, Light
    }}

Por isso basta consultar a API MediaWiki (action=query&prop=revisions)
e aplicar uma regex sobre o wikitext - sem HTML parsing, sem browser
automation.

Uso: python scripts/validate_source.py
"""

import json
import re
import urllib.request

API_URL = (
    "https://blox-fruits.fandom.com/api.php"
    "?action=query"
    "&titles=Blox_Fruits_%22Stock%22"
    "&prop=revisions"
    "&rvprop=content|ids|timestamp"
    "&rvslots=main"
    "&format=json"
)

USER_AGENT = "fruit-monitor-source-validation/0.1 (contato: felipe.cmaia@hotmail.com)"

CURRENT_STOCK_PATTERN = re.compile(r"\|\s*Current\s*=\s*(.*)")


def fetch_wikitext() -> tuple[str, int, str]:
    request = urllib.request.Request(API_URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=10) as response:
        payload = json.load(response)

    pages = payload["query"]["pages"]
    page = next(iter(pages.values()))
    revision = page["revisions"][0]
    wikitext = revision["slots"]["main"]["*"]
    return wikitext, revision["revid"], revision["timestamp"]


def extract_current_stock(wikitext: str) -> list[str]:
    match = CURRENT_STOCK_PATTERN.search(wikitext)
    if not match:
        raise ValueError("Bloco 'Current' nao encontrado no wikitext.")

    raw_line = match.group(1)
    names = [name.strip() for name in raw_line.split(",")]
    return [name for name in names if name]


def main() -> None:
    wikitext, revision_id, timestamp = fetch_wikitext()
    current_stock = extract_current_stock(wikitext)

    print(f"Revisao: {revision_id}")
    print(f"Timestamp: {timestamp}")
    print(f"Current Stock ({len(current_stock)} frutas):")
    for fruit in current_stock:
        print(f"  - {fruit}")


if __name__ == "__main__":
    main()
