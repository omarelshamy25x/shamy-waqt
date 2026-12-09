"""shamy-waqt: relative time in Egyptian Arabic, both directions.

Saying "بعد 3 أيام" and reading it back are the same vocabulary read two ways, so they live
together here. The forms are the ones people use in Cairo: a dual (يومين), a plural for three to
ten (أيام), the singular again above eleven, and the words for yesterday and tomorrow that no
number can replace.

    >>> import datetime as dt
    >>> from shamy_waqt import humanize, month_name
    >>> humanize(dt.timedelta(days=3), future=True)
    'بعد 3 أيام'
    >>> month_name(1)
    'يناير'
"""

from __future__ import annotations

from ._relative import (
    LEVANT_MONTHS,
    MONTHS,
    REGIONS,
    UNITS,
    UNIT_WORDS,
    WEEKDAYS,
    humanize,
    humanize_between,
    month_name,
    parse_relative,
    plural,
    weekday_name,
)

__version__ = "0.1.0"

__all__ = [
    "humanize",
    "humanize_between",
    "parse_relative",
    "plural",
    "month_name",
    "weekday_name",
    "MONTHS",
    "LEVANT_MONTHS",
    "REGIONS",
    "WEEKDAYS",
    "UNITS",
    "UNIT_WORDS",
]
