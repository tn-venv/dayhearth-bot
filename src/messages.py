"""Builds the English message that is posted to Discord.

Style is intentionally short: one title, one short block per special day.
If there is nothing to celebrate today, the message is empty (silent mode).
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta

from days import (
    ANNIVERSARY,
    BIRTHDAY,
    FLOATING,
    FOUNDING,
    MILESTONE,
    SpecialDay,
)

MONTH_NAMES = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]


def format_date(month: int, day: int) -> str:
    """`6, 15` -> `June 15`."""
    return f"{MONTH_NAMES[month - 1]} {day}"


def extra_line(day: SpecialDay, today: date) -> str:
    """The one-line highlight shown under the title.

    Birthdays never expose a year or an age — only "Happy Birthday!".
    """
    if day.kind == BIRTHDAY:
        return "Happy Birthday!"

    if day.since_year is None:
        return ""
    years = today.year - int(day.since_year)
    if years <= 0:
        return ""

    if day.kind == ANNIVERSARY:
        return f"{years} year{'s' if years != 1 else ''} since {day.since_year}!"
    if day.kind == FOUNDING:
        return f"{years} year{'s' if years != 1 else ''} of this community!"
    if day.kind == MILESTONE:
        return f"{years} year{'s' if years != 1 else ''} since this milestone!"
    return ""


def _nth_weekday(year: int, month: int, weekday: int, occurrence: int) -> date:
    """Return the n-th `weekday` of a month.

    `weekday` uses `date.weekday()` numbering (0 = Monday). A negative
    `occurrence` counts from the end, so -1 is the last one.
    """
    if occurrence > 0:
        first = date(year, month, 1)
        delta = (weekday - first.weekday()) % 7
        return first + timedelta(days=delta + 7 * (occurrence - 1))

    last_day = calendar.monthrange(year, month)[1]
    last = date(year, month, last_day)
    delta = (last.weekday() - weekday) % 7
    return last - timedelta(days=delta + 7 * (-occurrence - 1))


def _easter_sunday(year: int) -> date:
    """Easter Sunday, using the anonymous Gregorian algorithm."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def floating_date(day: SpecialDay, year: int) -> date | None:
    """Resolve the real calendar date of a floating holiday for `year`."""
    if not day.floating:
        return None
    if day.floating == "easter":
        return _easter_sunday(year)
    if day.floating == "good_friday":
        return _easter_sunday(year) - timedelta(days=2)
    rule = FLOATING.get(day.floating)
    if rule is None:
        return None
    weekday, occurrence = rule
    return _nth_weekday(year, day.month, weekday, occurrence)


def day_matches(day: SpecialDay, today: date) -> bool:
    """Does this day fall on `today`?

    February 29 is treated as February 28 in non-leap years, so a birthday is
    never silently skipped.
    """
    if day.floating:
        resolved = floating_date(day, today.year)
        return resolved is not None and resolved == today

    month, day_of_month = day.month_day
    if today.month == month and today.day == day_of_month:
        return True
    if month == 2 and day_of_month == 29 and today.month == 2 and today.day == 28:
        return not calendar.isleap(today.year)
    return False


def actual_date(day: SpecialDay, year: int) -> tuple[int, int]:
    """The (month, day) a holiday actually falls on in `year`."""
    resolved = floating_date(day, year)
    if resolved is not None:
        return resolved.month, resolved.day
    return day.month, day.day


def find_todays_days(all_days: list[SpecialDay], today: date) -> list[SpecialDay]:
    return [day for day in all_days if day_matches(day, today)]


def build_lines(days: list[SpecialDay], today: date) -> list[str]:
    """One short block per day."""
    lines: list[str] = []
    for day in days:
        lines.append(f"{day.emoji} **{day.name}**")
        extra = extra_line(day, today)
        if extra:
            lines.append(extra)
        if day.description:
            lines.append(day.description)
        if day.link:
            lines.append(day.link)
        lines.append("")
    return lines


def build_message(days: list[SpecialDay], today: date) -> str:
    """Full English message. Returns an empty string when there is nothing
    to post, so the caller can stay silent."""
    if not days:
        return ""

    title = f"📅 **{MONTH_NAMES[today.month - 1]} {today.day}** — Special Days"
    body = "\n".join(build_lines(days, today)).rstrip()
    return f"{title}\n\n{body}"

