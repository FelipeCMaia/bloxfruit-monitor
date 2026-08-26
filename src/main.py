import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from . import config
from .notifier import ConsoleNotifier, NotificationError, Notifier, TelegramNotifier
from .parser import normalize
from .state import load_state, save_state
from .stock_provider import StockFetchError, StockPage, fetch_stock_page

logger = logging.getLogger(__name__)

DEALER_LABELS = {
    "normal": "Blox Fruit Dealer",
    "mirage": "Advanced Blox Fruit Dealer (Mirage)",
}


def _default_notifier() -> Notifier:
    if config.TELEGRAM_BOT_TOKEN and config.TELEGRAM_CHAT_ID:
        return TelegramNotifier(config.TELEGRAM_BOT_TOKEN, config.TELEGRAM_CHAT_ID)
    logger.warning(
        "TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID ausentes - usando ConsoleNotifier"
    )
    return ConsoleNotifier()


def diff_stock(
    previous: list[str], current: list[str]
) -> tuple[list[str], list[str]]:
    previous_keys = {normalize(name) for name in previous}
    current_keys = {normalize(name) for name in current}

    added = [name for name in current if normalize(name) not in previous_keys]
    removed = [name for name in previous if normalize(name) not in current_keys]
    return added, removed


def merge_dealers(page: StockPage) -> tuple[list[str], dict[str, list[str]]]:
    """Combina Normal e Mirage numa lista unica (dedup por nome normalizado),
    junto com o mapeamento de quais dealers tem cada fruta."""
    dealers_by_key: dict[str, list[str]] = {}
    merged: list[str] = []
    seen: set[str] = set()

    for dealer, names in (("normal", page.normal), ("mirage", page.mirage)):
        for name in names:
            key = normalize(name)
            dealers_by_key.setdefault(key, []).append(dealer)
            if key not in seen:
                seen.add(key)
                merged.append(name)

    return merged, dealers_by_key


def build_alert_message(fruit: str, current_stock: list[str], dealers: list[str]) -> str:
    stock_lines = "\n".join(f"• {name}" for name in current_stock)
    dealer_names = " e ".join(DEALER_LABELS.get(d, d) for d in dealers)
    return (
        "🚨 BLOX FRUITS STOCK\n\n"
        f"🍈 {fruit} apareceu no estoque ({dealer_names})!\n\n"
        "Estoque atual:\n"
        f"{stock_lines}\n\n"
        "Detectado automaticamente pelo Blox Fruits Stock Monitor."
    )


def run_check(
    notifier: Optional[Notifier] = None, state_path: Optional[Path] = None
) -> None:
    notifier = notifier or _default_notifier()
    now = datetime.now(timezone.utc).isoformat()

    state = load_state(state_path)

    try:
        page = fetch_stock_page()
    except StockFetchError as exc:
        logger.error("Falha ao consultar a Fandom: %s", exc)
        state.last_check = now
        save_state(state, state_path)
        return

    current_stock, dealers_by_key = merge_dealers(page)

    if not current_stock:
        logger.error(
            "API retornou estoque vazio inesperadamente - "
            "ignorando esta checagem para nao corromper o estado"
        )
        state.last_check = now
        save_state(state, state_path)
        return

    logger.info("Estoque encontrado: %s", current_stock)

    added, removed = diff_stock(state.last_stock, current_stock)

    if not added and not removed:
        logger.info("Estoque nao mudou")
    else:
        logger.info("Novo estoque detectado - entrou: %s | saiu: %s", added, removed)

    removed_keys = {normalize(name) for name in removed}
    notified_names = {
        name for name in state.notified if normalize(name) not in removed_keys
    }
    notified_keys = {normalize(name) for name in notified_names}

    watchlist_keys = {normalize(name) for name in config.WATCHLIST}

    for fruit in current_stock:
        key = normalize(fruit)
        if key in watchlist_keys and key not in notified_keys:
            logger.info("Fruta desejada encontrada: %s", fruit)
            try:
                notifier.send(
                    build_alert_message(fruit, current_stock, dealers_by_key[key])
                )
            except NotificationError as exc:
                logger.error("Falha ao enviar alerta: %s", exc)
                continue
            notified_names.add(fruit)
            notified_keys.add(key)

    state.last_stock = current_stock
    state.notified = sorted(notified_names)
    state.last_revision_id = page.normal_resets_at
    state.last_check = now
    state.last_successful_check = now
    save_state(state, state_path)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    logging.basicConfig(level=config.LOG_LEVEL)
    logger.info("Monitor iniciado")
    run_check()
