import json
from datetime import date
from importlib import resources

import pytest

import libur_indonesia as li
from libur_indonesia import (
    Holiday,
    available_years,
    get_holiday,
    holidays,
    is_holiday,
    is_working_day,
    next_holiday,
)

# Totals stated in each year's SKB 3 Menteri (2025 includes the 18 Aug addition).
EXPECTED = {2025: (17, 11), 2026: (17, 8), 2027: (18, 8)}


def test_version():
    assert li.__version__ == "0.1.0"


def test_available_years():
    assert available_years() == sorted(EXPECTED)


@pytest.mark.parametrize("year", sorted(EXPECTED))
def test_counts_match_skb(year):
    libur, cuti = EXPECTED[year]
    all_ = holidays(year)
    assert len(holidays(year, include_cuti_bersama=False)) == libur
    assert sum(h.is_cuti_bersama for h in all_) == cuti


@pytest.mark.parametrize("year", sorted(EXPECTED))
def test_data_file_is_valid(year):
    raw = json.loads(
        (resources.files("libur_indonesia") / "data" / f"{year}.json").read_text("utf-8")
    )
    assert raw["year"] == year
    assert raw["sources"]
    dates = [h["date"] for h in raw["holidays"]]
    assert len(dates) == len(set(dates)), "duplicate date"
    for h in raw["holidays"]:
        d = date.fromisoformat(h["date"])
        assert d.year == year
        assert h["type"] in {"libur_nasional", "cuti_bersama"}
        assert h["name"].strip()


def test_sorted():
    hs = holidays(2026)
    assert [h.date for h in hs] == sorted(h.date for h in hs)


def test_known_dates():
    assert get_holiday(date(2026, 8, 17)).name == "Proklamasi Kemerdekaan"
    assert get_holiday(date(2026, 3, 21)).type == "libur_nasional"
    h = get_holiday(date(2025, 8, 18))
    assert h is not None and h.is_cuti_bersama


def test_cuti_bersama_filter():
    d = date(2026, 12, 24)
    assert is_holiday(d)
    assert not is_holiday(d, include_cuti_bersama=False)


def test_is_working_day():
    assert not is_working_day(date(2026, 8, 17))  # Monday, holiday
    assert not is_working_day(date(2026, 8, 15))  # Saturday
    assert is_working_day(date(2026, 8, 18))  # Tuesday
    assert is_working_day(date(2026, 12, 24), include_cuti_bersama=False)


def test_next_holiday():
    assert next_holiday(date(2026, 12, 25)).date == date(2027, 1, 1)
    assert next_holiday(date(2026, 12, 23)).date == date(2026, 12, 24)
    assert next_holiday(date(2026, 12, 23), include_cuti_bersama=False).date == date(2026, 12, 25)
    assert next_holiday(date(2027, 12, 31)) is None


def test_unknown_year():
    with pytest.raises(ValueError, match="No data for 1999"):
        holidays(1999)


def test_holiday_is_frozen():
    h = holidays(2026)[0]
    assert isinstance(h, Holiday)
    with pytest.raises(Exception):
        h.name = "x"
