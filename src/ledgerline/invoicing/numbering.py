"""Invoice numbering.

Numbers must be gapless and strictly increasing within a series — a tax authority treats a gap as a
suppressed invoice, so "just use a UUID" is not available to us.
"""
from __future__ import annotations

import re

_PATTERN = re.compile(r"^(?P<series>[A-Z]{2,4})-(?P<year>\d{4})-(?P<seq>\d{6})$")


def format_number(series: str, year: int, seq: int) -> str:
    if seq <= 0:
        raise ValueError("sequence starts at 1")
    return f"{series}-{year}-{seq:06d}"


def parse_number(number: str) -> tuple:
    m = _PATTERN.match(number or "")
    if not m:
        raise ValueError(f"not an invoice number: {number!r}")
    return m.group("series"), int(m.group("year")), int(m.group("seq"))


def next_number(previous: str) -> str:
    """The next number in the same series and year."""
    series, year, seq = parse_number(previous)
    return format_number(series, year, seq + 1)
