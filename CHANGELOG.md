# Changelog

## Unreleased

- `--humanize` and `--ago` answer a span too large for a `timedelta` with one line on stderr,
  the way they already answer an unreadable span, instead of printing a traceback.

- `parse_relative` reads `سنة` and `عام` as one year and `سنتين` and `عامين` as two. They were
  swapped, so `humanize()`'s own year phrases read back as the wrong span. The dual words are
  now listed in `DUAL_WORDS` instead of being found by their position in `UNIT_WORDS`.
- `humanize_between` uses calendar dates for spans from 24 hours to under a week, so yesterday
  and tomorrow are not confused with two days away. It says `أول امبارح` and `بعد بكرة` for
  the two-day calendar phrases, which `parse_relative` now matches before their shorter forms.
  Sub-day wording and `humanize(delta)`'s approximate elapsed-time buckets are unchanged.

## 0.1.0

- `humanize` and `humanize_between` say how far away a span is in Egyptian Arabic, with the
  dual, the plural for three to ten, the singular again above eleven, and the words for
  yesterday, tomorrow and now.
- `parse_relative` reads those phrases back, with Arabic-Indic digits or number words, and
  refuses text with no relative time or with two directions.
- `plural` gives the unit word on its own.
- `month_name` and `weekday_name` for the Egyptian calendar names, week starting on Saturday.
- A command line for all of it.
