import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DEFAULT_WATCHLIST = {
    "Kitsune",
    "Dragon",
    "Leopard",
    "Dough",
    "T-Rex",
}


def _env(name: str, default: str) -> str:
    """os.environ.get, mas trata valor vazio (ex.: 'SOURCE_URL=' no .env) como ausente."""
    value = os.environ.get(name)
    return value if value else default


def _load_watchlist() -> set[str]:
    raw = os.environ.get("WATCHLIST")
    if not raw:
        return set(DEFAULT_WATCHLIST)
    return {name.strip() for name in raw.split(",") if name.strip()}


WATCHLIST: set[str] = _load_watchlist()

SOURCE_URL = _env(
    "SOURCE_URL",
    "https://blox-fruits.fandom.com/api.php"
    "?action=query"
    "&titles=Blox_Fruits_%22Stock%22"
    "&prop=revisions"
    "&rvprop=content|ids|timestamp"
    "&rvslots=main"
    "&format=json",
)

USER_AGENT = _env(
    "USER_AGENT",
    "fruit-monitor/0.1 (contato: felipe.cmaia@hotmail.com)",
)

CHECK_INTERVAL = int(_env("CHECK_INTERVAL", "300"))

STATE_FILE = Path(_env("STATE_FILE", "state.json"))

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

LOG_LEVEL = _env("LOG_LEVEL", "INFO")
