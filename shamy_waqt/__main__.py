"""Command line entry point.

    shamy-waqt --humanize 3d          "بعد 3 أيام"
    shamy-waqt --ago 2h               "من ساعتين"
    shamy-waqt --parse "بعد 3 أيام"    the moment, as an ISO timestamp
    shamy-waqt --month 1              the Egyptian month name
    shamy-waqt --weekday 2026-12-05   the day of the week
"""

from __future__ import annotations

import argparse
import datetime as _dt
import re
import sys

from . import __version__, humanize, month_name, parse_relative, weekday_name

_SPAN = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*([smhdwy])\s*$", re.IGNORECASE)
_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800, "y": 365 * 86400}


def _span(text: str) -> _dt.timedelta:
    match = _SPAN.match(text)
    if not match:
        raise ValueError("a span looks like 3d, 2h or 90m; got %r" % text)
    amount, unit = match.groups()
    try:
        return _dt.timedelta(seconds=float(amount) * _SECONDS[unit.lower()])
    except OverflowError:
        raise ValueError("a span is too large; got %r" % text) from None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="shamy_waqt",
        description="Say how far away something is in Egyptian Arabic, and read it back.",
    )
    parser.add_argument("text", nargs="*", help="text to parse; reads standard input when empty")
    parser.add_argument("--humanize", metavar="SPAN", help="say how far a span is, in the future")
    parser.add_argument("--ago", metavar="SPAN", help="say how far a span is, in the past")
    parser.add_argument("--parse", action="store_true", help="read a relative time from the text")
    parser.add_argument("--month", metavar="N", type=int, help="the name of month N")
    parser.add_argument(
        "--region",
        default="egypt",
        help="month name region (default: egypt)",
    )
    parser.add_argument("--weekday", metavar="YYYY-MM-DD", help="the day of the week for a date")
    parser.add_argument("--version", action="version", version="shamy-waqt " + __version__)
    args = parser.parse_args(argv)

    try:
        if args.month is not None:
            result = month_name(args.month, region=args.region)
        elif args.weekday is not None:
            try:
                date = _dt.date.fromisoformat(args.weekday)
            except ValueError:
                raise ValueError(
                    "--weekday expects a valid date (YYYY-MM-DD), got %r" % args.weekday
                ) from None
            result = weekday_name(date)
        elif args.humanize:
            result = humanize(_span(args.humanize), future=True)
        elif args.ago:
            result = humanize(_span(args.ago), future=False)
        elif args.parse:
            text = " ".join(args.text) if args.text else sys.stdin.read()
            result = parse_relative(text).isoformat(timespec="minutes")
        else:
            parser.error("nothing to do: pass --humanize, --ago, --parse, --month or --weekday")
    except (TypeError, ValueError) as error:
        sys.stderr.write("error: %s\n" % error)
        return 1

    sys.stdout.write(result if result.endswith("\n") else result + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
