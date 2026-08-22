import json
import logging
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional

from . import config

logger = logging.getLogger(__name__)


@dataclass
class MonitorState:
    last_stock: list[str] = field(default_factory=list)
    notified: list[str] = field(default_factory=list)
    last_revision_id: Optional[int] = None
    last_check: Optional[str] = None
    last_successful_check: Optional[str] = None


def load_state(path: Optional[Path] = None) -> MonitorState:
    path = path or config.STATE_FILE
    if not path.exists():
        return MonitorState()

    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning(
            "Estado corrompido ou ilegivel em %s (%s) - iniciando do zero", path, exc
        )
        return MonitorState()

    return MonitorState(
        last_stock=data.get("last_stock", []),
        notified=data.get("notified", []),
        last_revision_id=data.get("last_revision_id"),
        last_check=data.get("last_check"),
        last_successful_check=data.get("last_successful_check"),
    )


def save_state(state: MonitorState, path: Optional[Path] = None) -> None:
    path = path or config.STATE_FILE
    with path.open("w", encoding="utf-8") as f:
        json.dump(asdict(state), f, indent=2, ensure_ascii=False)
