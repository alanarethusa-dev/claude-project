# libur-indonesia

Indonesian public holidays (**hari libur nasional**) and collective leave days (**cuti bersama**) for Python, taken from the official *Surat Keputusan Bersama (SKB) 3 Menteri*: the Minister of Religious Affairs, the Minister of Manpower, and the Minister of Administrative and Bureaucratic Reform.

- No dependencies, pure Python 3.10+
- Data shipped as plain JSON, one file per year, each with its legal basis and source links
- Typed (`py.typed`)

## Install

```bash
pip install libur-indonesia
```

## Usage

```python
from datetime import date
import libur_indonesia as libur

libur.is_holiday(date(2026, 8, 17))          # True
libur.get_holiday(date(2026, 8, 17)).name    # 'Proklamasi Kemerdekaan'

# Cuti bersama is included by default; exclude it if you only want libur nasional
libur.is_holiday(date(2026, 12, 24))                              # True (cuti bersama)
libur.is_holiday(date(2026, 12, 24), include_cuti_bersama=False)  # False

libur.is_working_day(date(2026, 8, 18))      # True (Mon-Fri and not a holiday)
libur.working_days_between(date(2026, 8, 17), date(2026, 8, 21))  # 4 (Mon Aug 17 is a holiday)
libur.next_holiday(date(2026, 12, 25))       # Holiday(date=2027-01-01, name='Tahun Baru 2027 Masehi', ...)

for h in libur.holidays(2027):
    print(h.date, h.type, h.name)

libur.available_years()                      # [2025, 2026, 2027]
```

`Holiday` is a frozen dataclass with `date`, `name`, `type` (`"libur_nasional"` or `"cuti_bersama"`) and an `is_cuti_bersama` property. Asking about a year with no data raises `ValueError`.

## Data coverage

| Year | Libur nasional | Cuti bersama | Legal basis |
|------|---------------:|-------------:|-------------|
| 2025 | 17 | 11 | SKB No. 1017/2024, 2/2024, 2/2024, plus the August 2025 amendment adding 18 Aug |
| 2026 | 17 | 8 | SKB No. 1497/2025, 2/2025, 5/2025 |
| 2027 | 18 | 8 | SKB No. 1205/2026, 3/2026, 2/2026 |

Source links for every year are inside each JSON file in [`src/libur_indonesia/data/`](src/libur_indonesia/data/).

Note: 2027 has two Isra Mikraj holidays (1448 H on 5 Jan and 1449 H on 26 Dec), because the Hijri calendar is about 11 days shorter than the Gregorian one.

Weekends are not listed. Regional holidays and one-off days off (for example election days) are not included unless they are in the SKB.

## Contributing

The government publishes the SKB for the next year around September. Adding a year is a single JSON file:

1. Copy an existing file in `src/libur_indonesia/data/` to `<year>.json`.
2. Fill in the dates from the official SKB (setneg.go.id, setkab.go.id or kemenpan.go.id), with `legal_basis` and `sources`.
3. Add the expected totals to `EXPECTED` in `tests/test_libur.py` and run `pytest`.

If the government amends an SKB during the year, please open an issue or a pull request with the official link.

## Development

```bash
pip install -e ".[test]"
pytest
```

## License

MIT
