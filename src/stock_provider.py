import json
import logging
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Optional

from . import config

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3
RETRY_BACKOFF_SECONDS = 2


class StockFetchError(Exception):
    """Falha ao consultar a API de stock da Fandom (rede, HTTP ou resposta inesperada)."""


@dataclass
class StockPage:
    normal: list[str]
    mirage: list[str]
    normal_resets_at: Optional[int] = None
    mirage_resets_at: Optional[int] = None


def _request_once(timeout: int) -> dict:
    request = urllib.request.Request(
        config.SOURCE_URL, headers={"User-Agent": config.USER_AGENT}
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        raise StockFetchError(f"Fandom respondeu HTTP {exc.code}: {exc.reason}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise StockFetchError(f"Falha de rede ao consultar a Fandom: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise StockFetchError(f"Resposta invalida da Fandom: {exc}") from exc


def _extract_names(entries) -> list[str]:
    return [entry["name"] for entry in entries]


def fetch_stock_page(
    timeout: int = 10, max_attempts: int = MAX_ATTEMPTS
) -> StockPage:
    last_error: Optional[StockFetchError] = None

    for attempt in range(1, max_attempts + 1):
        try:
            payload = _request_once(timeout)
            break
        except StockFetchError as exc:
            last_error = exc
            if attempt < max_attempts:
                logger.warning(
                    "Tentativa %s/%s de consultar a Fandom falhou: %s",
                    attempt,
                    max_attempts,
                    exc,
                )
                time.sleep(RETRY_BACKOFF_SECONDS * attempt)
    else:
        raise last_error

    try:
        normal = _extract_names(payload["normal"])
        mirage = _extract_names(payload["mirage"])
    except (KeyError, TypeError) as exc:
        raise StockFetchError(
            f"Formato inesperado na resposta da Fandom: {exc}"
        ) from exc

    return StockPage(
        normal=normal,
        mirage=mirage,
        normal_resets_at=payload.get("normalResetsAtEpochSecond"),
        mirage_resets_at=payload.get("mirageResetsAtEpochSecond"),
    )
