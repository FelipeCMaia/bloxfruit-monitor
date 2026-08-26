"""
Fase 1 (revalidada em 2026-08-26) - Validacao da fonte de dados.

Pergunta a responder: conseguimos obter programaticamente e de forma
confiavel a lista exata de frutas em estoque no Blox Fruit Dealer e no
Advanced Blox Fruit Dealer (Mirage)?

Descoberta original (wikitext estatico via template Stock/Main) ficou
obsoleta: em 2026-08-25 a wiki migrou o "Current Stock" para um sistema
automatico. O bloco {{Stock/Main|Current=...}} foi removido da pagina
Stock e a secao passou a ser renderizada por um widget (iframe) que
busca dados de uma API JSON publica e sem protecao Cloudflare:

    https://services.fandom.com/sidekicks/blox-fruits/stock

Resposta (formato):
    {
      "normal": [{"name": "Blade", "price": 30000, ...}, ...],
      "mirage": [{"name": "Buddha", "price": 1200000, ...}, ...],
      "normalResetsAtEpochSecond": 1787760000,
      "mirageResetsAtEpochSecond": 1787760000,
      "previousNormal": [...],
      "previousMirage": [...]
    }

Ou seja, ainda nao precisamos de HTML parsing nem de browser automation
- so que agora e uma API JSON direta em vez de wikitext com regex.

Uso: python scripts/validate_source.py
"""

import json
import urllib.request

API_URL = "https://services.fandom.com/sidekicks/blox-fruits/stock"

USER_AGENT = "fruit-monitor-source-validation/0.1 (contato: felipe.cmaia@hotmail.com)"


def fetch_stock() -> dict:
    request = urllib.request.Request(API_URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.load(response)


def main() -> None:
    payload = fetch_stock()

    normal = [entry["name"] for entry in payload["normal"]]
    mirage = [entry["name"] for entry in payload["mirage"]]

    print(f"Normal Dealer reset em (epoch): {payload.get('normalResetsAtEpochSecond')}")
    print(f"Normal Stock ({len(normal)} frutas): {', '.join(normal)}")
    print(f"Mirage Dealer reset em (epoch): {payload.get('mirageResetsAtEpochSecond')}")
    print(f"Mirage Stock ({len(mirage)} frutas): {', '.join(mirage)}")


if __name__ == "__main__":
    main()
