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

# --- Floating rules --------------------------------------------------------
# Some holidays do not have a fixed calendar date. Instead they are defined
# by a rule, e.g. "the fourth Thursday of November" (US Thanksgiving) or
# "the second Sunday of May" (Mother's Day).
#
# Each rule is a (weekday, occurrence) pair:
#   * weekday      — 0 = Monday ... 6 = Sunday  (matches `date.weekday()`)
#   * occurrence   — 1 = first, 2 = second, ... 5 = fifth,
#                     -1 = last one of that weekday in the month
FLOATING = {
    "us_mlk_day": (0, 3),        # 3rd Monday of January
    "us_thanksgiving": (3, 4),   # 4th Thursday of November
    "us_labor_day": (0, 1),      # 1st Monday of September
    "us_september_labor_day": (0, 1),  # same rule, kept for the US name
    "us_memorial_day": (0, -1),  # last Monday of May
    "us_columbus_day": (0, 2),   # 2nd Monday of October
    "mothers_day": (6, 2),       # 2nd Sunday of May
    "fathers_day": (6, 3),       # 3rd Sunday of June
    "black_friday": (4, 4),      # 4th Friday of November
    "cyber_monday": (0, 1),      # 1st Monday of December
    # Computed with the Gregorian algorithm instead of a weekday rule.
    "easter": (6, -1),
    "good_friday": (4, -1),      # the Friday before Easter
}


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
    # Optional key from `FLOATING`. When set, the real date is derived from
    # the rule instead of the fixed month/day (month/day are then ignored).
    floating: str | None = None

    def __post_init__(self) -> None:
        if not 1 <= int(self.month) <= 12:
            raise ValueError(f"month must be 1-12, got {self.month!r}")
        if not 1 <= int(self.day) <= 31:
            raise ValueError(f"day must be 1-31, got {self.day!r}")
        if self.kind not in KINDS:
            raise ValueError(f"unknown kind {self.kind!r}, expected one of {KINDS}")
        if self.floating is not None and self.floating not in FLOATING:
            raise ValueError(
                f"unknown floating rule {self.floating!r}, expected one of "
                f"{sorted(FLOATING)}"
            )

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
            "floating": self.floating,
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
            floating=raw.get("floating"),
        )

    @property
    def month_day(self) -> tuple[int, int]:
        return int(self.month), int(self.day)


# ---------------------------------------------------------------------------
# Your days go here.  Add as many as you like, in any order.
# ---------------------------------------------------------------------------
SPECIAL_DAYS: list[SpecialDay] = [
    SpecialDay(
        name="The Maintainer's Birthday",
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
        since_year=2021,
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
        since_year=2023,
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
        since_year=2023,
    ),
]

# ---------------------------------------------------------------------------
# International holidays
#
# These follow the Gregorian calendar and are widely observed across the
# Western world (with US conventions used for the federal holidays).
# Date-based holidays use `month`/`day`; the ones that move around use
# `floating` together with the month they fall in.
# ---------------------------------------------------------------------------
HOLIDAYS: list[SpecialDay] = [
    SpecialDay(
        name="New Year's Day",
        month=1,
        day=1,
        description=(
            "A brand new year begins. Wishing everyone a healthy, productive "
            "and joyful year ahead!"
        ),
        emoji="🎊",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="Martin Luther King Jr. Day",
        month=1,
        day=1,
        description=(
            "A federal holiday in the United States, honouring the life and "
            "legacy of Dr. Martin Luther King Jr."
        ),
        emoji="✊",
        kind=HOLIDAY,
        floating="us_mlk_day",
    ),
    SpecialDay(
        name="Valentine's Day",
        month=2,
        day=14,
        description=(
            "The day of hearts and flowers. Whether you are celebrating with "
            "someone or with your friends, spread a little warmth today."
        ),
        emoji="💝",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="International Women's Day",
        month=3,
        day=8,
        description=(
            "A global day celebrating the achievements, rights and contributions "
            "of women everywhere."
        ),
        emoji="🌷",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="St. Patrick's Day",
        month=3,
        day=17,
        description=(
            "The celebration of Irish culture — green everywhere, good food, "
            "and a little luck to go around."
        ),
        emoji="🍀",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="April Fools' Day",
        month=4,
        day=1,
        description=(
            "The one day of the year when a harmless prank is not only allowed "
            "but expected. Play nice!"
        ),
        emoji="🃏",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="Easter Sunday",
        month=4,
        day=1,
        description=(
            "The most important day of the Christian calendar, celebrating the "
            "resurrection of Jesus Christ."
        ),
        emoji="🐣",
        kind=HOLIDAY,
        floating="easter",
    ),
    SpecialDay(
        name="Good Friday",
        month=4,
        day=1,
        description=(
            "The Friday before Easter, a day of fasting and reflection in the "
            "Christian tradition."
        ),
        emoji="✝️",
        kind=HOLIDAY,
        floating="good_friday",
    ),
    SpecialDay(
        name="Earth Day",
        month=4,
        day=22,
        description=(
            "A global day dedicated to environmental protection and the planet "
            "we all share."
        ),
        emoji="🌍",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="Labour Day",
        month=5,
        day=1,
        description=(
            "A holiday honouring workers and the labour movement, celebrated on "
            "the first Monday of May in most countries."
        ),
        emoji="🛠️",
        kind=HOLIDAY,
        floating="us_labor_day",
    ),
    SpecialDay(
        name="Mother's Day",
        month=5,
        day=1,
        description=(
            "A day to thank and celebrate every mother — thank you for all the "
            "care, patience and love."
        ),
        emoji="🌷",
        kind=HOLIDAY,
        floating="mothers_day",
    ),
    SpecialDay(
        name="Memorial Day",
        month=5,
        day=1,
        description=(
            "A US federal holiday honouring the men and women who died in "
            "military service. It is also the unofficial start of summer."
        ),
        emoji="🎖️",
        kind=HOLIDAY,
        floating="us_memorial_day",
    ),
    SpecialDay(
        name="Cinco de Mayo",
        month=5,
        day=5,
        description=(
            "Celebrating the Mexican army's victory at the Battle of Puebla. "
            "The day is famous for tacos, mariachi and good food."
        ),
        emoji="🌮",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="Father's Day",
        month=6,
        day=1,
        description=(
            "A day to celebrate every father — thank you for the advice, the "
            "patience and the strength."
        ),
        emoji="👔",
        kind=HOLIDAY,
        floating="fathers_day",
    ),
    # SpecialDay(
    #     name="Pride Month",
    #     month=6,
    #     day=1,
    #     description=(
    #         "Pride Month celebrates LGBTQ+ communities and their allies, "
    #         "promoting visibility, acceptance and equality."
    #     ),
    #     emoji="🌈",
    #     kind=HOLIDAY,
    # ),
    # SpecialDay(
        # name="Independence Day",
        # month=7,
        # day=4,
        # description=(
            # "The national holiday of the United States, commemorating the "
            # "adoption of the Declaration of Independence in 1776."
        # ),
        # emoji="🎆",
        # kind=HOLIDAY,
    # ),
    SpecialDay(
        name="International Youth Day",
        month=8,
        day=12,
        description=(
            "A United Nations day celebrating young people and the issues "
            "that affect them around the world."
        ),
        emoji="🌟",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="Labor Day",
        month=9,
        day=1,
        description=(
            "The US federal holiday honouring the contributions of all workers. "
            "It is also the unofficial start of the school year."
        ),
        emoji="👷",
        kind=HOLIDAY,
        floating="us_september_labor_day",
    ),
    SpecialDay(
        name="Halloween",
        month=10,
        day=31,
        description=(
            "The night of ghosts, goblins and treats. A chance for a little "
            "playful spooky fun."
        ),
        emoji="🎃",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="Thanksgiving Day",
        month=11,
        day=1,
        description=(
            "A US holiday for giving thanks, sharing a meal with family and "
            "counting your blessings."
        ),
        emoji="🦃",
        kind=HOLIDAY,
        floating="us_thanksgiving",
    ),
    SpecialDay(
        name="Black Friday",
        month=11,
        day=1,
        description=(
            "The day after Thanksgiving, known worldwide for big discounts "
            "and very busy shops."
        ),
        emoji="🛍️",
        kind=HOLIDAY,
        floating="black_friday",
    ),
    SpecialDay(
        name="Cyber Monday",
        month=11,
        day=1,
        description=(
            "The online counterpart of Black Friday, with deals across every "
            "digital store."
        ),
        emoji="💻",
        kind=HOLIDAY,
        floating="cyber_monday",
    ),
    SpecialDay(
        name="Christmas Eve",
        month=12,
        day=24,
        description=(
            "The evening before Christmas Eve — time for decorations, family "
            "and a little holiday magic."
        ),
        emoji="🎄",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="Christmas Day",
        month=12,
        day=25,
        description=(
            "The most widely celebrated holiday in the world. Wishing everyone "
            "a warm, peaceful and joyful Christmas!"
        ),
        emoji="🎅",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="Boxing Day",
        month=12,
        day=26,
        description=(
            "A holiday tradition in the United Kingdom and several other "
            "countries, celebrated the day after Christmas."
        ),
        emoji="🥊",
        kind=HOLIDAY,
    ),
    SpecialDay(
        name="New Year's Eve",
        month=12,
        day=31,
        description=(
            "The last day of the year — a chance to say goodbye to the old one "
            "and toast the new one."
        ),
        emoji="🥂",
        kind=HOLIDAY,
    ),
]



