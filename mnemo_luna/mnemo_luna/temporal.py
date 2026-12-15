"""Conservative, source-anchored temporal normalization.

Bounds are inclusive calendar dates. A reported date is an anchor, never an
implicit event date. The resolver intentionally leaves unsupported expressions
unresolved rather than manufacturing precision or an event ordering.
"""

from __future__ import annotations

import calendar
import re
from datetime import date, timedelta
from typing import Any


_MONTHS = {name.lower(): i for i, name in enumerate(calendar.month_name) if name}
_MONTHS.update({name.lower(): i for i, name in enumerate(calendar.month_abbr) if name})
_WEEKDAYS = {name.lower(): i for i, name in enumerate(calendar.day_name)}
_NUMBERS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4,
            "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
_KO_NUMBERS = {"한": 1, "두": 2, "세": 3, "네": 4, "다섯": 5, "여섯": 6,
               "일": 1, "이": 2, "삼": 3, "사": 4, "오": 5, "육": 6}
_KO_UNITS = {"일": "day", "주": "week", "달": "month", "개월": "month", "년": "year"}
_EN_COUNT = r"(?:\d{1,9}|" + "|".join(_NUMBERS) + ")"
_KO_COUNT = r"(?:\d{1,9}|" + "|".join(_KO_NUMBERS) + ")"


def _count(word: str) -> int:
    if word.isdigit():
        return int(word)
    return _NUMBERS[word] if word in _NUMBERS else _KO_NUMBERS[word]


def _past_offset(text: str) -> tuple[bool, int, str] | None:
    """Read only explicit offset expressions. Preserve the source's precision."""
    m = re.fullmatch(rf"(exactly\s+)?({_EN_COUNT})\s+(days?|weeks?|months?|years?)\s+ago", text)
    if m:
        return bool(m[1]), _count(m[2]), m[3].rstrip("s")
    m = re.fullmatch(rf"(정확히\s*)?({_KO_COUNT})\s*(일|주|달|개월|년)\s*전", text)
    if m:
        return bool(m[1]), _count(m[2]), _KO_UNITS[m[3]]
    return None


def _offset_range(text: str) -> tuple[int, int, str] | None:
    """Return signed bounds for a literal range such as '2–3일 전'."""
    m = re.fullmatch(rf"({_EN_COUNT})\s*(?:[-~–—]|\bto\b)\s*({_EN_COUNT})\s+(days?|weeks?)\s+ago", text)
    if m:
        return -_count(m[2]), -_count(m[1]), m[3].rstrip("s")
    m = re.fullmatch(rf"({_KO_COUNT})\s*[-~–—]\s*({_KO_COUNT})\s*(일|주)\s*(전|후|뒤)", text)
    if m:
        a, b = _count(m[1]), _count(m[2])
        lo, hi = (-b, -a) if m[4] == "전" else (a, b)
        return lo, hi, _KO_UNITS[m[3]]
    return None


def validate_report_date(value: str | None) -> str | None:
    """Require an ISO date; callers must resolve datetime/timezone policy first."""
    if value is None:
        return None
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("reported_at must be an ISO YYYY-MM-DD date or null")
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as exc:
        raise ValueError("reported_at is not a valid calendar date") from exc


def _month_bounds(year: int, month: int) -> tuple[date, date]:
    return date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])


def _shift_month(year: int, month: int, offset: int) -> tuple[int, int]:
    total = year * 12 + month - 1 + offset
    return total // 12, total % 12 + 1


def _explicit(text: str) -> tuple[date, date, str] | None:
    """Parse explicit dates only. Missing years are never filled from the anchor."""
    text = text.strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m:
        value = date(*map(int, m.groups()))
        return value, value, "day"
    m = re.fullmatch(r"(\d{4})-(\d{2})", text)
    if m:
        start, end = _month_bounds(*map(int, m.groups()))
        return start, end, "month"
    m = re.fullmatch(r"(\d{4})", text)
    if m:
        year = int(m[1])
        return date(year, 1, 1), date(year, 12, 31), "year"
    # English month/day spellings; the complete source expression remains stored.
    m = re.fullmatch(r"([a-z]+)\.?\s+(\d{1,2})(?:st|nd|rd|th)?[,]?\s+(\d{4})", text)
    if m and m[1] in _MONTHS:
        value = date(int(m[3]), _MONTHS[m[1]], int(m[2]))
        return value, value, "day"
    m = re.fullmatch(r"(\d{1,2})(?:st|nd|rd|th)?\s+([a-z]+)\.?[,]?\s+(\d{4})", text)
    if m and m[2] in _MONTHS:
        value = date(int(m[3]), _MONTHS[m[2]], int(m[1]))
        return value, value, "day"
    m = re.fullmatch(r"([a-z]+)\.?\s+(\d{4})", text)
    if m and m[1] in _MONTHS:
        start, end = _month_bounds(int(m[2]), _MONTHS[m[1]])
        return start, end, "month"
    m = re.fullmatch(r"(\d{4})년\s*(\d{1,2})월(?:\s*(\d{1,2})일)?", text)
    if m:
        if m[3]:
            value = date(int(m[1]), int(m[2]), int(m[3]))
            return value, value, "day"
        start, end = _month_bounds(int(m[1]), int(m[2]))
        return start, end, "month"
    return None


def normalize_event_time(expression: str | None, reported_at: str | None) -> dict[str, Any]:
    """Return a conservative interval or an explicitly unresolved expression.

    ``candidates`` are explanatory possibilities, not facts or interval bounds.
    Relative weekday/weekend expressions remain unresolved because conventions
    vary. Other relative ranges use documented ISO calendar periods.
    """
    anchor = validate_report_date(reported_at)
    if expression is not None and not isinstance(expression, str):
        raise ValueError("event_time.expression must be a string or null")
    original = expression.strip() if expression is not None else None
    result: dict[str, Any] = {
        "expression": original or None, "start": None, "end": None,
        "precision": "unknown", "anchor": anchor, "ambiguous": False,
        "candidates": [], "note": "No event time stated.",
    }
    if not original:
        return result
    e = re.sub(r"\s+", " ", original.lower()).strip()
    e = re.sub(r"^(?:on|in|during)\s+", "", e)

    def resolved(start: date, end: date, precision: str, note: str) -> dict[str, Any]:
        return {**result, "start": start.isoformat(), "end": end.isoformat(),
                "precision": precision, "note": note}

    def unknown(note: str, *, candidates: list[str] | None = None) -> dict[str, Any]:
        return {**result, "ambiguous": True, "note": note, "candidates": candidates or []}

    try:
        explicit = _explicit(e)
        if explicit:
            return resolved(*explicit, "Explicit source date; original precision retained.")
        m = re.fullmatch(
            r"(?:from\s+|between\s+)?(\d{4}-\d{2}-\d{2})\s+(?:to|through|until|and|–|—|-)\s+(\d{4}-\d{2}-\d{2})", e
        )
        if m:
            start, end = date.fromisoformat(m[1]), date.fromisoformat(m[2])
            if end < start:
                return unknown("Source range ends before it starts; not reordered automatically.")
            return resolved(start, end, "range", "Explicit inclusive source date range.")
    except (ValueError, OverflowError):
        return unknown("Invalid calendar date in source expression; original retained.")

    # Vague quantities are never mapped to a guessed number such as few=3.
    if re.search(r"\b(?:few|several|couple|recently|sometime|around|approximately|about)\b", e) or e in {
        "the other day", "a while ago", "two weekends ago", "최근", "얼마 전"
    }:
        return unknown("Vague or approximate time; no exact date inferred.")
    if anchor is None:
        return unknown("No report-date anchor is available for this expression.")
    sd = date.fromisoformat(anchor)
    daily = {"today": 0, "yesterday": -1, "tomorrow": 1, "last night": -1,
             "오늘": 0, "어제": -1, "내일": 1, "어젯밤": -1}
    try:
        if e in daily:
            d = sd + timedelta(days=daily[e])
            return resolved(d, d, "day", "Relative day anchored to the session report date.")

        m = re.fullmatch(r"(last|this|next)\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)", e)
        if m:
            rel, weekday = m.groups()
            target = _WEEKDAYS[weekday]
            monday = sd - timedelta(days=sd.weekday())
            if rel == "last":
                conventional = sd - timedelta(days=(sd.weekday() - target) % 7 or 7)
                other = monday - timedelta(days=7) + timedelta(days=target)
            elif rel == "next":
                conventional = sd + timedelta(days=(target - sd.weekday()) % 7 or 7)
                other = monday + timedelta(days=7 + target)
            else:
                conventional = monday + timedelta(days=target)
                other = sd + timedelta(days=(target - sd.weekday()) % 7)
            candidates = sorted({conventional.isoformat(), other.isoformat()})
            return unknown("Relative weekday convention is not specified; candidate dates are not asserted facts.", candidates=candidates)

        m = re.fullmatch(r"(last|this|next)\s+weekend", e)
        if m:
            monday = sd - timedelta(days=sd.weekday())
            offset = {"last": -7, "this": 0, "next": 7}[m[1]]
            saturday = monday + timedelta(days=offset + 5)
            candidates = [saturday.isoformat(), (saturday + timedelta(days=1)).isoformat()]
            return unknown("Weekend and relative-week conventions are ambiguous; Saturday/Sunday candidates are illustrative.", candidates=candidates)

        korean_periods = {"지난주": "last week", "이번 주": "this week", "다음 주": "next week",
                          "지난달": "last month", "이번 달": "this month", "다음 달": "next month",
                          "작년": "last year", "올해": "this year", "내년": "next year"}
        period = korean_periods.get(e, e)
        m = re.fullmatch(r"(last|this|next)\s+(week|month|year)", period)
        if m:
            offset = {"last": -1, "this": 0, "next": 1}[m[1]]
            unit = m[2]
            if unit == "week":
                start = sd - timedelta(days=sd.weekday()) + timedelta(weeks=offset)
                return resolved(start, start + timedelta(days=6), "week", "ISO calendar week (Monday–Sunday), anchored to report date.")
            if unit == "month":
                y, month = _shift_month(sd.year, sd.month, offset)
                start, end = _month_bounds(y, month)
                return resolved(start, end, "month", "Calendar month, not a same-day-of-month event date.")
            year = sd.year + offset
            return resolved(date(year, 1, 1), date(year, 12, 31), "year", "Calendar year; month and day were not specified.")

        interval = _offset_range(e)
        if interval:
            lower, upper, unit = interval
            if upper < lower:
                return unknown("Reversed relative interval in source.")
            days = 7 if unit == "week" else 1
            return resolved(sd + timedelta(days=lower * days), sd + timedelta(days=upper * days),
                            "range", "Explicit relative offset interval.")

        offset = _past_offset(e)
        if offset:
            exact, n, unit = offset
            if unit == "day" or (unit == "week" and exact):
                d = sd - timedelta(days=n * (7 if unit == "week" else 1))
                return resolved(d, d, "day", "Explicit day offset anchored to report date.")
            if unit == "week":
                start = sd - timedelta(days=sd.weekday(), weeks=n)
                return resolved(start, start + timedelta(days=6), "week", "Approximate relative week; no exact weekday asserted.")
            if exact:
                # Month-end and leap-day policy matches the typed point shift.
                y, month = _shift_month(sd.year, sd.month, -n * (12 if unit == "year" else 1))
                d = date(y, month, min(sd.day, calendar.monthrange(y, month)[1]))
                return resolved(d, d, "day", "Explicit calendar shift, clamped to the last valid day.")
            if unit == "month":
                y, month = _shift_month(sd.year, sd.month, -n)
                start, end = _month_bounds(y, month)
                return resolved(start, end, "month", "Relative month retained at month precision.")
            year = sd.year - n
            return resolved(date(year, 1, 1), date(year, 12, 31), "year", "Relative year retained at year precision.")
    except (ValueError, OverflowError):
        return unknown("Date arithmetic falls outside valid calendar bounds; original retained.")

    return unknown("Unsupported or underspecified expression; no date inferred.")
