"""Terminal preview of the daily digest — no Discord token required.

Usage:
    python preview.py                 # show today's digest
    python preview.py 2026-06-15     # show the digest for a specific date
    python preview.py --all          # list every day in the calendar
"""

from __future__ import annotations

import sys
from datetime import datetime

import config
import messages
import storage
from days import HOLIDAYS, SPECIAL_DAYS


def all_days():
    return list(SPECIAL_DAYS) + list(HOLIDAYS) + storage.load_custom_days()


def main() -> None:
    args = [arg for arg in sys.argv[1:] if not arg.startswith("-")]

    if "--all" in sys.argv:
        year = datetime.now(config.get_timezone()).year
        builtin_count = len(SPECIAL_DAYS) + len(HOLIDAYS)
        print(f"Special days ({len(all_days())} total):\n")
        for index, day in enumerate(all_days()):
            if index < len(SPECIAL_DAYS):
                source = ""
            elif index < builtin_count:
                source = "  (holiday)"
            else:
                source = "  (runtime)"
            month, day_of_month = messages.actual_date(day, year)
            print(
                f"  {index:>2}. {day.emoji} {day.name} — "
                f"{messages.format_date(month, day_of_month)} "
                f"[{day.kind}]{source}"
            )
        print()
        return

    if args:
        try:
            target = datetime.strptime(args[0], "%Y-%m-%d")
        except ValueError:
            raise SystemExit(f"Invalid date: {args[0]} (expected YYYY-MM-DD)")
    else:
        target = datetime.now(config.get_timezone())

    day_list = messages.find_todays_days(all_days(), target.date())
    text = messages.build_message(day_list, target.date())
    if not text:
        print()
        print(f"🕊️  No special days on {target.date()} — the bot stays silent.")
        print()
        return

    print()
    print(text)
    print()


if __name__ == "__main__":
    main()
