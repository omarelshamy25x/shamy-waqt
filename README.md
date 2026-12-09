# shamy-waqt

[![PyPI version](https://img.shields.io/pypi/v/shamy-waqt.svg)](https://pypi.org/project/shamy-waqt/)
[![Python versions](https://img.shields.io/pypi/pyversions/shamy-waqt.svg)](https://pypi.org/project/shamy-waqt/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![tests](https://github.com/omarelshamy25x/shamy-waqt/actions/workflows/tests.yml/badge.svg)](https://github.com/omarelshamy25x/shamy-waqt/actions/workflows/tests.yml)
[![docs](https://img.shields.io/badge/docs-shamy%20hub-d7613c)](https://omarelshamy25x.github.io/shamy/)

Relative time in Egyptian Arabic, both directions.

الوقت النسبي بالعربية المصرية، في الاتجاهين.

Saying "بعد 3 أيام" and reading it back are the same vocabulary used two ways, so they live
together here. The forms are the ones people use in Cairo: a dual (`يومين`), a plural for three
to ten (`أيام`), the singular again above eleven, and the words for yesterday and tomorrow that
no number can replace.

```python
>>> import datetime as dt
>>> from shamy_waqt import humanize, parse_relative, month_name
>>> humanize(dt.timedelta(days=3), future=True)
'بعد 3 أيام'
>>> humanize(dt.timedelta(hours=2))
'من ساعتين'
>>> parse_relative("بعد 3 أيام")
datetime.datetime(...)
>>> month_name(1)
'يناير'
```

Pure Python, no dependencies, no network. Python 3.8 and up.

## Install

```
pip install shamy-waqt
```

Or clone it and `pip install -e .` if you want to work on it.

The other libraries in this family: shamy-arabic-nlp (normalization and Arabizi), shamy-huruf (spelling folding), shamy-tashkeel (vowel marks), shamy-tashih (typo repair), shamy-tarqim (punctuation), shamy-taqsim (clitics), shamy-arqam (digits and numbers), shamy-hijri (Umm al-Qura dates), shamy-waqt (relative time), shamy-jadwal (tables).

## What it does

`humanize(delta, future=False)` says how far a `timedelta` is using approximate elapsed-time
buckets. Under 45 seconds it says `دلوقتي` (now), between 24 and 36 hours it says `امبارح`
or `بكرا`, and everything else uses the real plural forms: `من ساعة`, `من ساعتين`,
`من 3 ساعات`, `بعد شهر`, `من سنة`. A delta alone cannot tell which calendar day it names.

`humanize_between(moment, now=None)` picks the direction from the two datetimes. For spans
from 24 hours to under a week, it counts calendar dates: yesterday is `امبارح`, tomorrow is
`بكرا`, the day before yesterday is `أول امبارح`, and the day after tomorrow is `بعد بكرة`.
Other day-scale phrases use the calendar day count. Spans under 24 hours keep the existing
minute/hour wording, even across midnight; spans of a week or more keep approximate units.

`parse_relative(text, now=None)` reads `دلوقتي`, `بكرة`, `امبارح`, `أول امبارح`, `بعد بكرة`,
and a direction with a number
and a unit: `بعد 3 أيام`, `من ساعتين`, `قبل ٥ دقايق`, `بعد نص ساعة`. Arabic-Indic digits and the
number words are both accepted, and the dual carries its own number: `ساعتين` is two hours, not
one. Text with no relative time, or with both directions in it, raises `ValueError` instead of
guessing. Fractional counts accept the ASCII dot (`1.5`) and Arabic decimal separator
(`١٫٥`). Commas and digit-grouping separators inside numbers (such as `1,5` or `1,000`)
are ambiguous and raise `ValueError` instead of truncating the count.

`plural(count, unit_index)` gives the unit word alone, which is what you need when you build the
sentence yourself. `month_name(month)` gives the Egyptian Gregorian month, `weekday_name(date)`
the day, with the week starting on Saturday.

## What it does not do

- **`humanize()` is lossy and is for display only.** Ten days is said as `بعد أسبوع` and comes
  back as seven days. Never store the phrase; store the timestamp.
- **It is Egyptian Arabic, not Modern Standard.** `غدا` and `أمس` are accepted when reading,
  because people paste them, but the library writes the Cairene forms.
- **It knows one set of month names.** `يناير` to `ديسمبر` is the Egyptian set; the Levant and
  Iraq use a different one (`كانون الثاني`, `شباط`, ...), which is not implemented yet and is
  filed as an issue rather than half-done.
- **It does not do time zones.** A `timedelta` has no zone, and `parse_relative` returns a naive
  datetime like the one you pass in. Convert to UTC yourself if the input is aware.
- **It does not parse absolute dates.** `٣ ديسمبر` and `2026-12-03` are a date-parsing job, not
  this one.

## Command line

```
shamy-waqt --humanize 3d           # بعد 3 أيام
shamy-waqt --ago 2h                # من ساعتين
shamy-waqt --parse "بعد 3 أيام"     # the moment, as an ISO timestamp
shamy-waqt --month 1               # يناير
shamy-waqt --weekday 2026-12-05    # السبت
```

Spans are `90s`, `5m`, `2h`, `3d`, `2w`, `1y`.

## Contributing

Good first issues are labelled in the tracker. Tests are plain pytest, no network:

```
pip install -e .[test]
pytest
```

## License

MIT.
