"""Indonesian national holidays (libur nasional) and cuti bersama, per SKB 3 Menteri."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache
from importlib import resources

__all__ = [
    "Holiday", "holidays", "get_holiday", "is_holiday",
    "is_working_day", "working_days_between", "next_holiday", "available_years", "__version__",
]
__version__ = "0.1.0"


@dataclass(frozen=True)
class Holiday:
    date: date
    name: str
    type: str  # "libur_nasional" or "cuti_bersama"

    @property
    def is_cuti_bersama(self) -> bool:
        return self.type == "cuti_bersama"


def available_years() -> list[int]:
    folder = resources.files(__package__) / "data"
    return sorted(int(p.name[:-5]) for p in folder.iterdir() if p.name.endswith(".json"))


@lru_cache(maxsize=None)
def _load(year: int) -> tuple[Holiday, ...]:
    path = resources.files(__package__) / "data" / f"{year}.json"
    if not path.is_file():
        raise ValueError(f"No data for {year}. Available years: {available_years()}")
    raw = json.loads(path.read_text(encoding="utf-8"))
    items = [
        Holiday(date.fromisoformat(h["date"]), h["name"], h["type"])
        for h in raw["holidays"]
    ]
    return tuple(sorted(items, key=lambda h: h.date))


def holidays(year: int, include_cuti_bersama: bool = True) -> list[Holiday]:
    """All holidays in a year, sorted by date."""
    return [h for h in _load(year) if include_cuti_bersama or not h.is_cuti_bersama]


def get_holiday(d: date, include_cuti_bersama: bool = True) -> Holiday | None:
    """The holiday on date d, or None."""
    for h in holidays(d.year, include_cuti_bersama):
        if h.date == d:
            return h
    return None


def is_holiday(d: date, include_cuti_bersama: bool = True) -> bool:
    """True if d is an official holiday. Weekends are not counted."""
    return get_holiday(d, include_cuti_bersama) is not None


def is_working_day(d: date, include_cuti_bersama: bool = True) -> bool:
    """True if d is Monday to Friday and not a holiday."""
    return d.weekday() < 5 and not is_holiday(d, include_cuti_bersama)


def working_days_between(start: date, end: date, include_cuti_bersama: bool = True) -> int:
    """Number of working days from start to end, both inclusive. Returns 0 if end < start."""
    if end < start:
        return 0
    for year in range(start.year, end.year + 1):
        _load(year)
    count = 0
    current = start
    step = timedelta(days=1)
    while current <= end:
        if is_working_day(current, include_cuti_bersama):
            count += 1
        current += step
    return count


def next_holiday(after: date | None = None, include_cuti_bersama: bool = True) -> Holiday | None:
    """The first holiday strictly after the given date (default: today)."""
    after = after or date.today()
    for year in available_years():
        if year < after.year:
            continue
        for h in holidays(year, include_cuti_bersama):
            if h.date > after:
                return h
    return None
