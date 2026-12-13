"""The list of special days.

THIS IS THE FILE YOU EDIT to add new days.

Every entry is a `SpecialDay`:

    SpecialDay(
        name="...",           # English title shown in the message
        month=6,              # 1-12
        day=15,               # 1-31
        description="...",    # English blurb (one or two sentences)
        emoji="🎂",           # emoji shown next to the title
        kind="birthday",      # birthday | anniversary | founding | milestone | holiday
        since_year=None,      # optional start year (founding / release year)
        link=None,            # optional: URL appended to the entry
    )

`kind` controls the one-line highlight added under the title:
  * "birthday"    -> "Happy Birthday!"   (never shows a year or an age)
  * "anniversary" -> "X years since XXXX!"
  * "founding"    -> "X years of this community!"
  * "milestone"   -> "X years since this milestone!"
  * "holiday"     -> no extra line

If there is no special day today, the bot stays silent and posts nothing.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

BIRTHDAY = "birthday"
ANNIVERSARY = "anniversary"
FOUNDING = "founding"
MILESTONE = "milestone"
HOLIDAY = "holiday"

KINDS = (BIRTHDAY, ANNIVERSARY, FOUNDING, MILESTONE, HOLIDAY)


@dataclass(frozen=True)
class SpecialDay:
    """A single recurring day worth celebrating."""

    name: str
    month: int
    day: int
    description: str
    emoji: str = "📌"
    kind: str = ANNIVERSARY
    since_year: int | None = None
    link: str | None = None

    def __post_init__(self) -> None:
        if not 1 <= int(self.month) <= 12:
            raise ValueError(f"month must be 1-12, got {self.month!r}")
        if not 1 <= int(self.day) <= 31:
            raise ValueError(f"day must be 1-31, got {self.day!r}")
        if self.kind not in KINDS:
            raise ValueError(f"unknown kind {self.kind!r}, expected one of {KINDS}")

    # -- (de)serialisation used by the JSON store -----------------------------
    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "month": int(self.month),
            "day": int(self.day),
            "description": self.description,
            "emoji": self.emoji,
            "kind": self.kind,
            "since_year": self.since_year,
            "link": self.link,
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "SpecialDay":
        return cls(
            name=str(raw["name"]),
            month=int(raw["month"]),
            day=int(raw["day"]),
            description=str(raw.get("description", "")),
            emoji=str(raw.get("emoji", "📌")),
            kind=str(raw.get("kind", ANNIVERSARY)),
            since_year=raw.get("since_year"),
            link=raw.get("link"),
        )

    @property
    def month_day(self) -> tuple[int, int]:
        return int(self.month), int(self.day)


# ---------------------------------------------------------------------------
# Your days go here.  Add as many as you like, in any order.
# ---------------------------------------------------------------------------
SPECIAL_DAYS: list[SpecialDay] = [
    SpecialDay(
        name="Evan Yang's Birthday (aiwonderland)",
        month=12,
        day=9,
        description=(
            "Today is the birthday of the person who builds and maintains this "
            "project. A huge thank you for every late-night bug fix and every "
            "feature shipped!"
        ),
        emoji="🎂",
        kind=BIRTHDAY,
    ),
    SpecialDay(
        name="Community Creation Day",
        month=10,
        day=18,
        description=(
            "The day our community was created. Thanks to everyone who joined, "
            "shared ideas and made this place what it is today."
        ),
        emoji="🌱",
        kind=FOUNDING,
        since_year=2026,
    ),
    SpecialDay(
        name="Repository Creation Day",
        month=9,
        day=12,
        description=(
            "The day this repository was created. What started as a single script "
            "has grown into a project used by people around the world."
        ),
        emoji="📦",
        kind=ANNIVERSARY,
        since_year=2026,
    ),
    SpecialDay(
        name="First Release",
        month=9,
        day=13,
        description=(
            "The very first public release. A special milestone for every project — "
            "the moment the idea became something people could actually use."
        ),
        emoji="🚀",
        kind=MILESTONE,
        since_year=2026,
    ),
]
