"""Tests for the Egyptian relative time, in both directions."""

import datetime as dt
import os
import subprocess
import sys

import pytest

import shamy_waqt
from shamy_waqt import (
    LEVANT_MONTHS,
    MONTHS,
    REGIONS,
    WEEKDAYS,
    humanize,
    humanize_between,
    month_name,
    parse_relative,
    plural,
    weekday_name,
)

ENV = dict(os.environ, PYTHONIOENCODING="utf-8")
NOW = dt.datetime(2026, 12, 6, 18, 0)


def _run(*args, **kwargs):
    """Run the CLI as UTF-8 in both directions, whatever the platform default is."""
    kwargs.pop("text", None)
    return subprocess.run(*args, env=ENV, encoding="utf-8", errors="replace", **kwargs)


# --- the forms -------------------------------------------------------------


@pytest.mark.parametrize(
    "count, expected",
    [
        (1, "يوم"),
        (2, "يومين"),
        (3, "أيام"),
        (10, "أيام"),
        (11, "يوم"),
        (100, "يوم"),
    ],
)
def test_a_day_has_a_singular_a_dual_a_plural_and_a_singular_again(count, expected):
    assert plural(count, 3) == expected


def test_the_hour_and_the_minute_have_their_own_forms():
    assert plural(1, 4) == "ساعة"
    assert plural(2, 4) == "ساعتين"
    assert plural(4, 4) == "ساعات"
    assert plural(2, 5) == "دقيقتين"
    assert plural(5, 5) == "دقايق"


def test_a_fraction_takes_the_singular():
    assert plural(0.5, 4) == "ساعة"


# --- saying it -------------------------------------------------------------


@pytest.mark.parametrize(
    "delta, past, future",
    [
        (dt.timedelta(seconds=10), "دلوقتي", "دلوقتي"),
        (dt.timedelta(minutes=1), "من دقيقة", "بعد دقيقة"),
        (dt.timedelta(minutes=5), "من 5 دقايق", "بعد 5 دقايق"),
        (dt.timedelta(hours=1), "من ساعة", "بعد ساعة"),
        (dt.timedelta(hours=3), "من 3 ساعات", "بعد 3 ساعات"),
        (dt.timedelta(days=1), "امبارح", "بكرا"),
        (dt.timedelta(days=2), "من يومين", "بعد يومين"),
        (dt.timedelta(days=3), "من 3 أيام", "بعد 3 أيام"),
        (dt.timedelta(days=30), "من شهر", "بعد شهر"),
        (dt.timedelta(days=400), "من سنة", "بعد سنة"),
    ],
)
def test_a_span_is_said_the_way_a_person_says_it(delta, past, future):
    assert humanize(delta) == past
    assert humanize(delta, future=True) == future


def test_the_sign_of_the_delta_does_not_matter():
    assert humanize(dt.timedelta(hours=-2)) == humanize(dt.timedelta(hours=2))


def test_humanize_rejects_a_number():
    with pytest.raises(TypeError):
        humanize(3600)


def test_humanize_between_picks_the_direction():
    moment = NOW + dt.timedelta(days=3)
    assert humanize_between(moment, NOW) == "بعد 3 أيام"
    assert humanize_between(NOW - dt.timedelta(days=3), NOW) == "من 3 أيام"


@pytest.mark.parametrize(
    "now, moment, expected",
    [
        (dt.datetime(2026, 12, 9, 23), dt.datetime(2026, 12, 8, 5), "امبارح"),
        (dt.datetime(2026, 12, 9, 1), dt.datetime(2026, 12, 10, 23), "بكرا"),
        (dt.datetime(2026, 12, 9, 1), dt.datetime(2026, 12, 7, 23), "أول امبارح"),
        (dt.datetime(2026, 12, 9, 23), dt.datetime(2026, 12, 7, 1), "أول امبارح"),
        (dt.datetime(2026, 12, 9, 23), dt.datetime(2026, 12, 11, 5), "بعد بكرة"),
        (dt.datetime(2026, 12, 9, 1), dt.datetime(2026, 12, 11, 23), "بعد بكرة"),
        (dt.datetime(2026, 12, 9, 23), dt.datetime(2026, 12, 12, 1), "بعد 3 أيام"),
        (dt.datetime(2026, 12, 9, 1), dt.datetime(2026, 12, 6, 23), "من 3 أيام"),
        (dt.datetime(2026, 12, 31, 1), dt.datetime(2027, 1, 1, 23), "بكرا"),
        (dt.datetime(2027, 1, 1, 23), dt.datetime(2026, 12, 31, 1), "امبارح"),
        (dt.datetime(2026, 12, 9, 23), dt.datetime(2026, 12, 16, 1), "بعد 7 أيام"),
    ],
)
def test_humanize_between_names_the_calendar_day_and_reads_it_back(now, moment, expected):
    assert humanize_between(moment, now) == expected
    assert parse_relative(expected, now).date() == moment.date()


@pytest.mark.parametrize("minutes", [0, 10, 60, 180, 1439])
@pytest.mark.parametrize("direction", [-1, 1])
def test_humanize_between_preserves_subday_phrases(minutes, direction):
    now = dt.datetime(2026, 12, 9, 23, 50)
    delta = dt.timedelta(minutes=minutes * direction)
    assert humanize_between(now + delta, now) == humanize(delta, future=direction > 0)


# --- reading it back -------------------------------------------------------


@pytest.mark.parametrize(
    "text, expected",
    [
        ("بعد 3 أيام", NOW + dt.timedelta(days=3)),
        ("من ساعتين", NOW - dt.timedelta(hours=2)),
        ("قبل ٥ دقايق", NOW - dt.timedelta(minutes=5)),
        ("بعد نص ساعة", NOW + dt.timedelta(minutes=30)),
        ("من يوم", NOW - dt.timedelta(days=1)),
        ("بكرة", NOW + dt.timedelta(days=1)),
        ("امبارح", NOW - dt.timedelta(days=1)),
        ("دلوقتي", NOW),
    ],
)
def test_a_relative_time_is_read_back(text, expected):
    assert parse_relative(text, NOW) == expected


@pytest.mark.parametrize("text", ["بعد بكرة", "بعد بكرا", "بعد بكره", "بعد غدا", "بعد  بكرة"])
def test_day_after_tomorrow_is_matched_before_tomorrow(text):
    assert parse_relative(text, NOW) == NOW + dt.timedelta(days=2)


@pytest.mark.parametrize("text", ["أول امبارح", "اول امبارح", "أول أمس", "أول\tامبارح"])
def test_day_before_yesterday_is_matched_before_yesterday(text):
    assert parse_relative(text, NOW) == NOW - dt.timedelta(days=2)


def test_saying_it_and_reading_it_agree_where_the_span_is_exact():
    for days in (1, 2, 3, 30):
        said = humanize(dt.timedelta(days=days), future=True)
        assert parse_relative(said, NOW) == NOW + dt.timedelta(days=days)


@pytest.mark.parametrize(
    "text, days",
    [
        ("بعد سنة", 365),
        ("بعد عام", 365),
        ("بعد سنتين", 730),
        ("بعد عامين", 730),
        ("من سنة", -365),
        ("من سنتين", -730),
        ("بعد 1 سنة", 365),
        ("بعد 3 سنين", 1095),
        ("بعد 3 سنوات", 1095),
    ],
)
def test_a_year_word_names_its_own_number(text, days):
    assert parse_relative(text, NOW) == NOW + dt.timedelta(days=days)


UNIT_SECONDS = {
    "minute": 60,
    "hour": 3600,
    "day": 24 * 3600,
    "week": 7 * 24 * 3600,
    "month": 30 * 24 * 3600,
    "year": 365 * 24 * 3600,
}


@pytest.mark.parametrize("unit", sorted(UNIT_SECONDS))
@pytest.mark.parametrize("count", [1, 2, 3])
@pytest.mark.parametrize("future", [True, False])
def test_every_unit_round_trips_at_one_two_and_three(unit, count, future):
    span = dt.timedelta(seconds=count * UNIT_SECONDS[unit])
    said = humanize(span, future=future)
    assert parse_relative(said, NOW) == (NOW + span if future else NOW - span)


def test_a_rounded_span_reads_back_rounded():
    # 10 days is said as a week, so it comes back as a week. That is the price of a human
    # phrase, and it is why humanize() is for display and never for storage.
    said = humanize(dt.timedelta(days=10), future=True)
    assert said == "بعد أسبوع"
    assert parse_relative(said, NOW) == NOW + dt.timedelta(days=7)


@pytest.mark.parametrize("text", ["hello", "", "بعد", "أيام"])
def test_text_without_a_relative_time_is_refused(text):
    with pytest.raises(ValueError):
        parse_relative(text, NOW)


def test_two_directions_at_once_is_refused():
    with pytest.raises(ValueError):
        parse_relative("من بعد 3 أيام", NOW)


def test_parsing_rejects_a_non_string():
    with pytest.raises(TypeError):
        parse_relative(3, NOW)


@pytest.mark.parametrize(
    "number, minutes",
    [
        ("1.5", 90),
        ("2.75", 165),
        ("0.5", 30),
        ("1\u066b5", 90),
        ("\u0661\u066b\u0665", 90),
        ("\u06f1\u066b\u06f5", 90),
        ("3", 180),
    ],
)
def test_fractional_relative_time(number, minutes):
    text = "\u0642\u0628\u0644 " + number + " \u0633\u0627\u0639\u0629"
    assert parse_relative(text, NOW) == NOW - dt.timedelta(minutes=minutes)


@pytest.mark.parametrize("number", ["1,5", "1,25", "1,000", "1\u066c000", "1.2.3", "1,,5", "1.5,2"])
def test_ambiguous_or_malformed_numeric_counts_are_refused(number):
    text = "\u0628\u0639\u062f " + number + " \u064a\u0648\u0645"
    with pytest.raises(ValueError) as exc:
        parse_relative(text, NOW)
    assert text in str(exc.value)


def test_fractional_days_with_arabic_decimal_separator():
    assert parse_relative("\u0628\u0639\u062f 2\u066b5 \u0623\u064a\u0627\u0645", NOW) == NOW + dt.timedelta(days=2.5)


# --- the calendar ----------------------------------------------------------


def test_there_are_twelve_egyptian_months():
    assert len(MONTHS) == 12
    assert month_name(1) == "يناير"
    assert month_name(1, region="egypt") == "يناير"
    assert month_name(12) == "ديسمبر"


@pytest.mark.parametrize(
    "month, expected",
    [
        (1, "كانون الثاني"),
        (2, "شباط"),
        (3, "آذار"),
        (4, "نيسان"),
        (5, "أيار"),
        (6, "حزيران"),
        (7, "تموز"),
        (8, "آب"),
        (9, "أيلول"),
        (10, "تشرين الأول"),
        (11, "تشرين الثاني"),
        (12, "كانون الأول"),
    ],
)
def test_there_are_twelve_levantine_months(month, expected):
    assert len(LEVANT_MONTHS) == 12
    assert set(REGIONS) == {"egypt", "levant"}
    assert month_name(month, region="levant") == expected


def test_month_name_rejects_an_unknown_region():
    with pytest.raises(ValueError, match="egypt, levant"):
        month_name(1, region="gulf")


@pytest.mark.parametrize("month", [0, 13, -1])
def test_a_month_outside_the_year_is_refused(month):
    with pytest.raises(ValueError):
        month_name(month)


@pytest.mark.parametrize("month", ["1", 1.0, None, True, False])
def test_month_name_rejects_a_non_integer(month):
    with pytest.raises(TypeError, match="month_name"):
        month_name(month)


@pytest.mark.parametrize("month", [0, 13])
def test_month_name_still_rejects_an_integer_out_of_range(month):
    with pytest.raises(ValueError):
        month_name(month)


def test_the_week_starts_on_saturday():
    assert len(WEEKDAYS) == 7
    assert WEEKDAYS[0] == "السبت"
    assert weekday_name(dt.date(2026, 12, 5)) == "السبت"
    assert weekday_name(dt.date(2026, 12, 6)) == "الحد"


# --- the package -----------------------------------------------------------


def test_the_docstring_examples_run():
    import doctest

    failures = doctest.testmod(shamy_waqt)
    assert failures.failed == 0


def test_the_version_is_declared():
    assert shamy_waqt.__version__ == "0.1.0"


# --- command line ----------------------------------------------------------


def test_the_cli_says_a_future_span():
    out = _run([sys.executable, "-m", "shamy_waqt", "--humanize", "3d"], capture_output=True, check=True)
    assert out.stdout.strip() == "بعد 3 أيام"


def test_the_cli_says_a_past_span():
    out = _run([sys.executable, "-m", "shamy_waqt", "--ago", "2h"], capture_output=True, check=True)
    assert out.stdout.strip() == "من ساعتين"


def test_the_cli_parses_a_relative_time():
    out = _run([sys.executable, "-m", "shamy_waqt", "--parse", "بعد 3 أيام"], capture_output=True, check=True)
    assert dt.datetime.fromisoformat(out.stdout.strip())


def test_the_cli_names_a_month():
    out = _run([sys.executable, "-m", "shamy_waqt", "--month", "1"], capture_output=True, check=True)
    assert out.stdout.strip() == "يناير"


def test_the_cli_names_a_levantine_month():
    out = _run(
        [sys.executable, "-m", "shamy_waqt", "--month", "1", "--region", "levant"],
        capture_output=True,
        check=True,
    )
    assert out.stdout.strip() == "كانون الثاني"


def test_the_cli_reports_an_unknown_region_without_a_traceback():
    out = _run(
        [sys.executable, "-m", "shamy_waqt", "--month", "1", "--region", "gulf"],
        capture_output=True,
    )
    assert out.returncode == 1
    assert "error:" in out.stderr
    assert "Traceback" not in out.stderr


def test_the_cli_names_a_weekday():
    out = _run([sys.executable, "-m", "shamy_waqt", "--weekday", "2026-12-10"], capture_output=True, check=True)
    assert out.stdout.strip() == "الخميس"


@pytest.mark.parametrize("value", ["2026-13-01", "2026-02-30", "nonsense", ""])
def test_the_cli_explains_an_invalid_weekday_date(value):
    out = _run([sys.executable, "-m", "shamy_waqt", "--weekday", value], capture_output=True)
    assert out.returncode == 1
    assert out.stdout == ""
    assert out.stderr.strip() == f"error: --weekday expects a valid date (YYYY-MM-DD), got {value!r}"


def test_the_cli_reports_a_bad_span_without_a_traceback():
    out = _run([sys.executable, "-m", "shamy_waqt", "--humanize", "soon"], capture_output=True)
    assert out.returncode == 1
    assert "error:" in out.stderr
    assert "Traceback" not in out.stderr


@pytest.mark.parametrize(
    "flag,value",
    [("--humanize", "1000000000d"), ("--ago", "3000000y"), ("--humanize", "999999999y")],
)
def test_the_cli_names_a_span_too_large_for_a_timedelta(flag, value):
    out = _run([sys.executable, "-m", "shamy_waqt", flag, value], capture_output=True)
    assert out.returncode == 1
    assert out.stdout == ""
    assert out.stderr.strip() == f"error: a span is too large; got {value!r}"
    assert "Traceback" not in out.stderr


# --- number words beyond ten ------------------------------------------------


@pytest.mark.parametrize(
    "text, days",
    [
        ("بعد عشرين يوم", 20),
        ("بعد ثلاثين يوم", 30),
        ("بعد أربعين يوم", 40),
        ("بعد خمسين يوم", 50),
        ("بعد ستين يوم", 60),
        ("بعد سبعين يوم", 70),
        ("بعد تمانين يوم", 80),
        ("بعد تسعين يوم", 90),
        ("بعد مية يوم", 100),
        ("بعد ميتين يوم", 200),
        ("بعد ألف يوم", 1000),
        ("بعد ألفين يوم", 2000),
        ("بعد ثلاثة يوم", 3),
        ("بعد اثنين يوم", 2),
    ],
)
def test_a_number_word_beyond_ten_names_its_own_number(text, days):
    assert parse_relative(text, NOW) == NOW + dt.timedelta(days=days)


def test_a_tens_word_names_minutes_too():
    assert parse_relative("من عشرين دقيقة", NOW) == NOW - dt.timedelta(minutes=20)


@pytest.mark.parametrize(
    "word",
    [
        "أحدعشر",
        "حداشر",
        "اتناشر",
        "خمسة عشر",
        "تلاتاشر",
        "ستة عشر",
        "مائتين",
        "ثلاثمائة",
        "آلاف",
        "مليون",
    ],
)
def test_a_number_word_the_table_cannot_read_is_refused(word):
    with pytest.raises(ValueError) as exc:
        parse_relative("بعد " + word + " يوم", NOW)
    assert word in str(exc.value)


def test_the_known_words_keep_their_values():
    assert parse_relative("بعد عشرة أيام", NOW) == NOW + dt.timedelta(days=10)
    assert parse_relative("بعد تلاتة أيام", NOW) == NOW + dt.timedelta(days=3)
    assert parse_relative("بعد نص ساعة", NOW) == NOW + dt.timedelta(minutes=30)


def test_digits_and_duals_are_unchanged():
    assert parse_relative("بعد ٢٠ يوم", NOW) == NOW + dt.timedelta(days=20)
    assert parse_relative("من ساعتين", NOW) == NOW - dt.timedelta(hours=2)
    assert parse_relative("بعد يوم", NOW) == NOW + dt.timedelta(days=1)
