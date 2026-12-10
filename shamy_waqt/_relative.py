"""Saying how long ago something happened, and reading that back.

English has one plural rule and one set of time words. Egyptian Arabic has a dual, a plural for
three to ten, a singular again above eleven, and its own word for yesterday that is not "the
day before". A relative time that ignores that reads like a translation, so this module keeps
the forms the language actually uses.
"""

from __future__ import annotations

import datetime as _dt
import re

#: The Egyptian Gregorian month names, January first.
MONTHS = (
    "\u064a\u0646\u0627\u064a\u0631",
    "\u0641\u0628\u0631\u0627\u064a\u0631",
    "\u0645\u0627\u0631\u0633",
    "\u0623\u0628\u0631\u064a\u0644",
    "\u0645\u0627\u064a\u0648",
    "\u064a\u0648\u0646\u064a\u0648",
    "\u064a\u0648\u0644\u064a\u0648",
    "\u0623\u063a\u0633\u0637\u0633",
    "\u0633\u0628\u062a\u0645\u0628\u0631",
    "\u0623\u0643\u062a\u0648\u0628\u0631",
    "\u0646\u0648\u0641\u0645\u0628\u0631",
    "\u062f\u064a\u0633\u0645\u0628\u0631",
)

#: The Levantine and Iraqi Gregorian month names (Syria, Lebanon, Jordan, Palestine, Iraq),
#: January first, following Unicode CLDR (ar_LB / ar_SY / ar_JO / ar_PS / ar_IQ).
LEVANT_MONTHS = (
    "\u0643\u0627\u0646\u0648\u0646 \u0627\u0644\u062b\u0627\u0646\u064a",
    "\u0634\u0628\u0627\u0637",
    "\u0622\u0630\u0627\u0631",
    "\u0646\u064a\u0633\u0627\u0646",
    "\u0623\u064a\u0627\u0631",
    "\u062d\u0632\u064a\u0631\u0627\u0646",
    "\u062a\u0645\u0648\u0632",
    "\u0622\u0628",
    "\u0623\u064a\u0644\u0648\u0644",
    "\u062a\u0634\u0631\u064a\u0646 \u0627\u0644\u0623\u0648\u0644",
    "\u062a\u0634\u0631\u064a\u0646 \u0627\u0644\u062b\u0627\u0646\u064a",
    "\u0643\u0627\u0646\u0648\u0646 \u0627\u0644\u0623\u0648\u0644",
)

#: Supported month-name regions, keyed by region name.
REGIONS = {
    "egypt": MONTHS,
    "levant": LEVANT_MONTHS,
}

#: The week, starting on Saturday, which is how the week is printed in Egypt.
WEEKDAYS = (
    "\u0627\u0644\u0633\u0628\u062a",
    "\u0627\u0644\u062d\u062f",
    "\u0627\u0644\u0627\u062a\u0646\u064a\u0646",
    "\u0627\u0644\u062a\u0644\u0627\u062a",
    "\u0627\u0644\u0623\u0631\u0628\u0639",
    "\u0627\u0644\u062e\u0645\u064a\u0633",
    "\u0627\u0644\u062c\u0645\u0639\u0629",
)

#: Each unit as (seconds, one, two, few, many), where ``few`` is used for three to ten and
#: ``many`` for eleven and above. The singular after eleven is not a typo: that is the rule.
UNITS = (
    (365 * 24 * 3600, "\u0633\u0646\u0629", "\u0633\u0646\u062a\u064a\u0646", "\u0633\u0646\u064a\u0646", "\u0633\u0646\u0629"),
    (30 * 24 * 3600, "\u0634\u0647\u0631", "\u0634\u0647\u0631\u064a\u0646", "\u0634\u0647\u0648\u0631", "\u0634\u0647\u0631"),
    (7 * 24 * 3600, "\u0623\u0633\u0628\u0648\u0639", "\u0623\u0633\u0628\u0648\u0639\u064a\u0646", "\u0623\u0633\u0627\u0628\u064a\u0639", "\u0623\u0633\u0628\u0648\u0639"),
    (24 * 3600, "\u064a\u0648\u0645", "\u064a\u0648\u0645\u064a\u0646", "\u0623\u064a\u0627\u0645", "\u064a\u0648\u0645"),
    (3600, "\u0633\u0627\u0639\u0629", "\u0633\u0627\u0639\u062a\u064a\u0646", "\u0633\u0627\u0639\u0627\u062a", "\u0633\u0627\u0639\u0629"),
    (60, "\u062f\u0642\u064a\u0642\u0629", "\u062f\u0642\u064a\u0642\u062a\u064a\u0646", "\u062f\u0642\u0627\u064a\u0642", "\u062f\u0642\u064a\u0642\u0629"),
    (1, "\u062b\u0627\u0646\u064a\u0629", "\u062b\u0627\u0646\u064a\u062a\u064a\u0646", "\u062b\u0648\u0627\u0646\u064a", "\u062b\u0627\u0646\u064a\u0629"),
)

#: The words the parser accepts for each unit, keyed by the index in :data:`UNITS`.
UNIT_WORDS = (
    ("\u0633\u0646\u0629", "\u0633\u0646\u062a\u064a\u0646", "\u0633\u0646\u064a\u0646", "\u0633\u0646\u0648\u0627\u062a", "\u0639\u0627\u0645", "\u0639\u0627\u0645\u064a\u0646"),
    ("\u0634\u0647\u0631", "\u0634\u0647\u0631\u064a\u0646", "\u0634\u0647\u0648\u0631"),
    ("\u0623\u0633\u0628\u0648\u0639", "\u0623\u0633\u0628\u0648\u0639\u064a\u0646", "\u0623\u0633\u0627\u0628\u064a\u0639"),
    ("\u064a\u0648\u0645", "\u064a\u0648\u0645\u064a\u0646", "\u0623\u064a\u0627\u0645"),
    ("\u0633\u0627\u0639\u0629", "\u0633\u0627\u0639\u062a\u064a\u0646", "\u0633\u0627\u0639\u0627\u062a"),
    ("\u062f\u0642\u064a\u0642\u0629", "\u062f\u0642\u064a\u0642\u062a\u064a\u0646", "\u062f\u0642\u0627\u064a\u0642", "\u062f\u0642\u0627\u0626\u0642"),
    ("\u062b\u0627\u0646\u064a\u0629", "\u062b\u0627\u0646\u064a\u062a\u064a\u0646", "\u062b\u0648\u0627\u0646\u064a"),
)

#: The dual forms, which carry their own number: سنتين and عامين are two years, ساعتين two hours.
#: Named here rather than read from a position in :data:`UNIT_WORDS`, so a row with a second
#: word for the singular, like عام next to سنة, cannot turn a singular into a dual.
DUAL_WORDS = frozenset(
    (
        "\u0633\u0646\u062a\u064a\u0646",
        "\u0639\u0627\u0645\u064a\u0646",
        "\u0634\u0647\u0631\u064a\u0646",
        "\u0623\u0633\u0628\u0648\u0639\u064a\u0646",
        "\u064a\u0648\u0645\u064a\u0646",
        "\u0633\u0627\u0639\u062a\u064a\u0646",
        "\u062f\u0642\u064a\u0642\u062a\u064a\u0646",
        "\u062b\u0627\u0646\u064a\u062a\u064a\u0646",
    )
)

#: The words that mean "now", "yesterday" and "tomorrow".
NOW_WORDS = ("\u062f\u0644\u0648\u0642\u062a\u064a", "\u062f\u0644\u0648\u0642\u062a\u0649", "\u0627\u0644\u0622\u0646", "\u0627\u0644\u0627\u0646", "\u062d\u0627\u0644\u0627")
YESTERDAY_WORDS = ("\u0627\u0645\u0628\u0627\u0631\u062d", "\u0623\u0645\u0633", "\u0627\u0645\u0633")
TOMORROW_WORDS = ("\u0628\u0643\u0631\u0627", "\u0628\u0643\u0631\u0629", "\u0628\u0643\u0631\u0647", "\u063a\u062f\u0627", "\u063a\u062f\u0627\u064b")

_ARABIC_DIGITS = "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669"
_PERSIAN_DIGITS = "\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9"

_TO_ASCII = {}
for _set in (_ARABIC_DIGITS, _PERSIAN_DIGITS):
    for _index, _char in enumerate(_set):
        _TO_ASCII[_char] = "0123456789"[_index]

_NUMBER_WORDS = {
    "\u0648\u0627\u062d\u062f": 1,
    "\u0648\u0627\u062d\u062f\u0629": 1,
    "\u0627\u062a\u0646\u064a\u0646": 2,
    "\u0627\u062b\u0646\u064a\u0646": 2,  # MSA
    "\u062b\u0644\u0627\u062b\u0629": 3,  # MSA
    "\u062a\u0644\u0627\u062a\u0629": 3,
    "\u062a\u0644\u0627\u062a": 3,
    "\u0623\u0631\u0628\u0639\u0629": 4,
    "\u062e\u0645\u0633\u0629": 5,
    "\u0633\u062a\u0629": 6,
    "\u0633\u0628\u0639\u0629": 7,
    "\u062a\u0645\u0627\u0646\u064a\u0629": 8,
    "\u062a\u0633\u0639\u0629": 9,
    "\u0639\u0634\u0631\u0629": 10,
    "\u0639\u0634\u0631\u064a\u0646": 20,
    "\u062b\u0644\u0627\u062b\u064a\u0646": 30,
    "\u0623\u0631\u0628\u0639\u064a\u0646": 40,
    "\u062e\u0645\u0633\u064a\u0646": 50,
    "\u0633\u062a\u064a\u0646": 60,
    "\u0633\u0628\u0639\u064a\u0646": 70,
    "\u062a\u0645\u0627\u0646\u064a\u0646": 80,
    "\u062a\u0633\u0639\u064a\u0646": 90,
    "\u0623\u0644\u0641\u064a\u0646": 2000,  # before ألف: ألف is its prefix
    "\u0623\u0644\u0641": 1000,
    "\u0645\u064a\u062a\u064a\u0646": 200,
    "\u0645\u064a\u0629": 100,
    "\u0646\u0635": 0.5,
}

#: Number words the parser recognises as numbers but deliberately does not read:
#: reading them wrong would be worse than refusing. Checked before the known
#: words so "خمسة عشر" (fifteen) is refused instead of silently read as five.
_UNREADABLE_NUMBER_WORDS = (
    "\u062d\u062f\u0627\u0634\u0631",
    "\u0623\u062d\u062f\u0639\u0634\u0631",
    "\u0627\u062d\u062f\u0639\u0634\u0631",
    "\u0627\u062a\u0646\u0627\u0634\u0631",
    "\u0627\u062b\u0646\u0627\u0634\u0631",
    "\u0627\u062b\u0646\u0627\u0639\u0634\u0631",
    "\u0627\u062b\u0646\u0627 \u0639\u0634\u0631",
    "\u062a\u0644\u0627\u062a\u0627\u0634\u0631",
    "\u062b\u0644\u0627\u062b\u0629 \u0639\u0634\u0631",
    "\u062b\u0644\u0627\u062b \u0639\u0634\u0631",
    "\u0623\u0631\u0628\u0639\u062a\u0639\u0634\u0631",
    "\u0627\u0631\u0628\u0639\u062a\u0639\u0634\u0631",
    "\u0623\u0631\u0628\u0639\u0629 \u0639\u0634\u0631",
    "\u062e\u0645\u0633\u0637\u0627\u0634\u0631",
    "\u062e\u0645\u0633\u062a\u0627\u0634\u0631",
    "\u062e\u0645\u0633\u0629 \u0639\u0634\u0631",
    "\u0633\u062a\u0627\u0634\u0631",
    "\u0633\u062a\u0629 \u0639\u0634\u0631",
    "\u0633\u0628\u0639\u062a\u0639\u0634\u0631",
    "\u0633\u0628\u0639\u0629 \u0639\u0634\u0631",
    "\u062a\u0645\u0646\u062a\u0639\u0634\u0631",
    "\u062a\u0645\u0627\u0646\u064a\u0629 \u0639\u0634\u0631",
    "\u062a\u0633\u0639\u062a\u0639\u0634\u0631",
    "\u062a\u0633\u0639\u0629 \u0639\u0634\u0631",
    "\u0645\u0627\u0626\u062a\u064a\u0646",
    "\u0645\u0626\u062a\u064a\u0646",
    "\u062a\u0644\u0627\u062a\u0645\u064a\u0629",
    "\u062b\u0644\u0627\u062b\u0645\u0627\u0626\u0629",
    "\u062b\u0644\u0627\u062b \u0645\u0627\u0626\u0629",
    "\u0623\u0631\u0628\u0639\u0645\u064a\u0629",
    "\u062e\u0645\u0633\u0645\u064a\u0629",
    "\u0633\u062a\u0645\u064a\u0629",
    "\u0633\u0628\u0639\u0645\u064a\u0629",
    "\u062a\u0633\u0639\u0645\u064a\u0629",
    "\u0622\u0644\u0627\u0641",
    "\u0645\u0644\u064a\u0648\u0646",
    "\u0645\u0644\u064a\u0648\u0646\u064a\u0646",
    "\u0645\u0644\u064a\u0627\u0631",
)

_PAST = ("\u0645\u0646", "\u0642\u0628\u0644")
_FUTURE = ("\u0628\u0639\u062f",)


def _to_ascii_digits(text: str) -> str:
    return "".join(_TO_ASCII.get(char, char) for char in text)


def plural(count: float, unit_index: int) -> str:
    """The unit word for ``count``, in the form the language uses.

    ``1 يوم``, ``2 يومين``, ``3 أيام``, ``11 يوم``: the dual and the plural for three to ten are
    real forms, and the singular comes back above eleven. A fraction uses the singular too.
    """
    _, one, two, few, many = UNITS[unit_index]
    if count == 1:
        return one
    if count == 2:
        return two
    if count != int(count):
        return one
    if 3 <= count <= 10:
        return few
    return many


def _digits(number: float) -> str:
    if number == int(number):
        return str(int(number))
    return ("%g" % number)


def _phrase(count: float, unit_index: int, future: bool) -> str:
    word = plural(count, unit_index)
    if count in (1, 2):
        # "بعد يومين" and "من ساعة" read better than "بعد 2 يومين": the dual and the singular
        # already carry the number, so a digit in front of them reads like a translation.
        body = word
    else:
        body = "%s %s" % (_digits(count), word)
    return ("\u0628\u0639\u062f " if future else "\u0645\u0646 ") + body


def humanize(delta, future: bool = False) -> str:
    """Say how far away ``delta`` is, in Egyptian Arabic.

    ``delta`` is a :class:`datetime.timedelta`. With ``future`` the phrase starts with بعد,
    otherwise with من. Under 45 seconds it says "دلوقتي" (now), and between 24 and 36 hours
    it says yesterday or tomorrow. These elapsed-time buckets are approximate: a timedelta
    has no calendar dates. Use :func:`humanize_between` for calendar-correct day phrases.
    """
    if not isinstance(delta, _dt.timedelta):
        raise TypeError("humanize() expects a timedelta, got %s" % type(delta).__name__)
    seconds = abs(delta.total_seconds())
    if seconds < 45:
        return "\u062f\u0644\u0648\u0642\u062a\u064a"
    if seconds < 90:
        return _phrase(1, 5, future)
    if seconds < 45 * 60:
        return _phrase(round(seconds / 60), 5, future)
    if seconds < 90 * 60:
        return _phrase(1, 4, future)
    if seconds < 24 * 3600:
        return _phrase(round(seconds / 3600), 4, future)
    if seconds < 36 * 3600:
        return "\u0628\u0643\u0631\u0627" if future else "\u0627\u0645\u0628\u0627\u0631\u062d"
    if seconds < 7 * 24 * 3600:
        return _phrase(round(seconds / (24 * 3600)), 3, future)
    if seconds < 30 * 24 * 3600:
        return _phrase(round(seconds / (7 * 24 * 3600)), 2, future)
    if seconds < 365 * 24 * 3600:
        return _phrase(round(seconds / (30 * 24 * 3600)), 1, future)
    return _phrase(round(seconds / (365 * 24 * 3600)), 0, future)


def humanize_between(moment, now=None) -> str:
    """Say how far ``moment`` is from ``now``, using dates for day-scale phrases.

    Spans under 24 hours keep the minute/hour wording. From 24 hours to under a week,
    count calendar days; larger spans keep :func:`humanize`'s approximate unit buckets.
    """
    now = now or _dt.datetime.now()
    delta = moment - now
    if 24 * 3600 <= abs(delta.total_seconds()) < 7 * 24 * 3600:
        days = (moment.date() - now.date()).days
        day_names = {
            -2: "\u0623\u0648\u0644 \u0627\u0645\u0628\u0627\u0631\u062d",
            -1: "\u0627\u0645\u0628\u0627\u0631\u062d",
            1: "\u0628\u0643\u0631\u0627",
            2: "\u0628\u0639\u062f \u0628\u0643\u0631\u0629",
        }
        if days in day_names:
            return day_names[days]
        return _phrase(abs(days), 3, future=days > 0)
    return humanize(delta, future=moment > now)


def _find_unit(text: str):
    """The unit in ``text`` as ``(index, word)``, matching the longest word first.

    Longest first matters: ساعتين holds ساعة inside it, and the dual is the one that says two.
    """
    best = None
    for index, words in enumerate(UNIT_WORDS):
        for word in words:
            if word in text and (best is None or len(word) > len(best[1])):
                best = (index, word)
    return best


def _find_count(text: str):
    """The number in ``text``, as digits or as a word."""
    digits = _to_ascii_digits(text)
    # Read the complete numeric token before deciding whether it is valid.
    # A comma can mean a decimal or thousands separator; do not guess.
    match = re.search(r"\d+(?:[.,\u066b\u066c]+\d+)*", digits)
    if match:
        number = match.group()
        if not re.fullmatch(r"\d+(?:[.\u066b]\d+)?", number):
            raise ValueError("ambiguous or malformed number in %r" % text)
        return float(number.replace("\u066b", "."))
    # A number word we know we cannot read is refused here, before the known
    # words, so "خمسة عشر" is refused instead of silently read as five.
    for word in _UNREADABLE_NUMBER_WORDS:
        if word in text:
            raise ValueError("cannot read the number word %r in %r" % (word, text))
    for word, value in _NUMBER_WORDS.items():
        if word in text:
            return value
    return None


def parse_relative(text: str, now=None):
    """Read a relative time and return the moment it points at.

    Accepts ``دلوقتي``, ``بكرة``, ``امبارح``, ``بعد بكرة``, ``أول امبارح``,
    and a direction with a number and a unit:
    ``بعد 3 أيام``, ``من ساعتين``, ``قبل ٥ دقايق``. Raises ``ValueError`` when the text holds no
    relative time rather than guessing, because a wrong date is worse than no date.
    """
    if not isinstance(text, str):
        raise TypeError("parse_relative() expects a str, got %s" % type(text).__name__)
    now = now or _dt.datetime.now()
    stripped = text.strip()
    for word in NOW_WORDS:
        if word in stripped:
            return now
    # Match the two-day phrases before their shorter tomorrow/yesterday words.
    day_text = " ".join(stripped.split())
    for word in TOMORROW_WORDS:
        if "\u0628\u0639\u062f " + word in day_text:
            return now + _dt.timedelta(days=2)
    for word in YESTERDAY_WORDS:
        if any(prefix + word in day_text for prefix in ("\u0623\u0648\u0644 ", "\u0627\u0648\u0644 ")):
            return now - _dt.timedelta(days=2)
    for word in TOMORROW_WORDS:
        if word in stripped:
            return now + _dt.timedelta(days=1)
    for word in YESTERDAY_WORDS:
        if word in stripped:
            return now - _dt.timedelta(days=1)
    found = _find_unit(stripped)
    if found is None:
        raise ValueError("no relative time in %r" % text)
    unit_index, word = found
    count = _find_count(stripped)
    if count is None:
        # The dual word carries its own number: ساعتين is two hours, not one.
        count = 2 if word in DUAL_WORDS else 1
    seconds = count * UNITS[unit_index][0]
    future = any(word in stripped for word in _FUTURE)
    past = any(word in stripped for word in _PAST)
    if not future and not past:
        raise ValueError("no direction in %r: say بعد or من" % text)
    if future and past:
        raise ValueError("both directions in %r" % text)
    return now + _dt.timedelta(seconds=seconds if future else -seconds)


def month_name(month: int, region: str = "egypt") -> str:
    """The Gregorian month name for ``month`` (1 to 12) in ``region``."""
    # bool is an int in Python, but True is not a month. A float is rejected too:
    # 1.5 has no answer, and a float month usually means a parse went wrong.
    if isinstance(month, bool) or not isinstance(month, int):
        raise TypeError("month_name() expects an int, got %s" % type(month).__name__)
    if not 1 <= month <= 12:
        raise ValueError("month must be 1 to 12, got %r" % month)
    if region not in REGIONS:
        raise ValueError(
            "unknown region %r; expected one of: %s" % (region, ", ".join(REGIONS))
        )
    return REGIONS[region][month - 1]


def weekday_name(moment) -> str:
    """The Egyptian name of the day, with the week starting on Saturday."""
    if isinstance(moment, _dt.date) and not isinstance(moment, _dt.datetime):
        moment = _dt.datetime(moment.year, moment.month, moment.day)
    return WEEKDAYS[(moment.weekday() + 2) % 7]
