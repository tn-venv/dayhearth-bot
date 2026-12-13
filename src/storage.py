"""Persistent storage for runtime-added days and bot state.

Two JSON files live in `data/`:

* `custom_days.json`  - days added at runtime with the `/addday` command.
* `state.json`       - the channel to post to and the date of the last post.

Everything is written atomically so a crash mid-write cannot corrupt the file.
"""

from __future__ import annotations

import json
import tempfile
from datetime import date
from pathlib import Path
from typing import Any

from config import DATA_DIR
from days import SpecialDay

CUSTOM_DAYS_FILE = DATA_DIR / "custom_days.json"
STATE_FILE = DATA_DIR / "state.json"


def _read_json(path: Path, default: Any) -> Any:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Write to a temp file first, then replace -> atomic on Windows and POSIX.
    with tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8",
        dir=str(path.parent),
        prefix=path.name,
        suffix=".tmp",
        delete=False,
    ) as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        temp_path = Path(handle.name)
    temp_path.replace(path)


# --- custom days ------------------------------------------------------------


def load_custom_days() -> list[SpecialDay]:
    """Load the days that were added at runtime."""
    raw = _read_json(CUSTOM_DAYS_FILE, [])
    if not isinstance(raw, list):
        return []
    days: list[SpecialDay] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        try:
            days.append(SpecialDay.from_dict(item))
        except (KeyError, ValueError, TypeError):
            # Skip malformed rows instead of crashing the bot.
            continue
    return days


def save_custom_days(days: list[SpecialDay]) -> None:
    _write_json(CUSTOM_DAYS_FILE, [day.to_dict() for day in days])


def add_custom_day(day: SpecialDay) -> list[SpecialDay]:
    days = load_custom_days()
    days.append(day)
    save_custom_days(days)
    return days


def remove_custom_day(index: int) -> tuple[list[SpecialDay], SpecialDay | None]:
    """Remove a custom day by index; returns the new list and the removed item."""
    days = load_custom_days()
    if not 0 <= index < len(days):
        return days, None
    removed = days.pop(index)
    save_custom_days(days)
    return days, removed


# --- bot state --------------------------------------------------------------


def load_state() -> dict[str, Any]:
    state = _read_json(STATE_FILE, {})
    return state if isinstance(state, dict) else {}


def save_state(state: dict[str, Any]) -> None:
    _write_json(STATE_FILE, state)


def get_last_sent_date() -> date | None:
    raw = load_state().get("last_sent_date")
    if not raw:
        return None
    try:
        return date.fromisoformat(str(raw))
    except ValueError:
        return None


def set_last_sent_date(value: date) -> None:
    state = load_state()
    state["last_sent_date"] = value.isoformat()
    save_state(state)


def get_state_channel_id() -> int | None:
    raw = load_state().get("channel_id")
    try:
        return int(raw)
    except (TypeError, ValueError):
        return None


def set_state_channel_id(channel_id: int) -> None:
    state = load_state()
    state["channel_id"] = int(channel_id)
    save_state(state)
