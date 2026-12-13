"""Configuration for the Special Days bot.

Values are read from environment variables (a local `.env` file is loaded
automatically if present) so that secrets never live in source control.

The `.env` file is looked up in this folder first, then in the project root,
so you can keep it either place.
"""

from __future__ import annotations

import os
from datetime import timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# src/ — this folder
BASE_DIR = Path(__file__).resolve().parent
# project root — one level up (holds .venv)
PROJECT_ROOT = BASE_DIR.parent
DATA_DIR = BASE_DIR / "data"


def _load_dotenv(path: Path) -> None:
    """Load a very small subset of .env files into os.environ."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


_load_dotenv(BASE_DIR / ".env")
_load_dotenv(PROJECT_ROOT / ".env")

# --- Discord ---------------------------------------------------------------
DISCORD_TOKEN: str = os.getenv("DISCORD_TOKEN", "").strip()
# Channel that receives the daily digest. Override at runtime with /setchannel.
CHANNEL_ID: int = int(os.getenv("CHANNEL_ID", "0") or 0)

# --- Scheduling ------------------------------------------------------------
TIMEZONE: str = os.getenv("TIMEZONE", "Asia/Shanghai").strip()
# Used only when the tz database is unavailable (e.g. Windows without tzdata).
FALLBACK_UTC_OFFSET_HOURS: int = int(os.getenv("FALLBACK_UTC_OFFSET_HOURS", "8"))

DATA_DIR.mkdir(parents=True, exist_ok=True)


def get_timezone() -> timezone | ZoneInfo:
    """Return the timezone used to decide what 'today' means."""
    try:
        return ZoneInfo(TIMEZONE)
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        return timezone(timedelta(hours=FALLBACK_UTC_OFFSET_HOURS))
