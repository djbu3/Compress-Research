"""Language-neutral temporal operations. Arithmetic is exact; interpretation is not."""
from __future__ import annotations

import calendar
import re
import unicodedata
from datetime import date, timedelta
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .temporal import _offset_range, _past_offset

Unit = Literal["day", "week", "month", "year"]
Weekday = Literal["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


class Program(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    canonical: str = Field(min_length=1, description="Short English gloss, not a date calculation")


class Shift(Program):
    kind: Literal["shift"]
    offset: int
    unit: Unit


class Period(Program):
    kind: Literal["period"]
    offset: int
    unit: Unit


class WeekdayInWeek(Program):
    kind: Literal["weekday"]
    week_offset: int
    weekday: Weekday


class Absolute(Program):
    kind: Literal["absolute"]
    year: int = Field(ge=1, le=9999)
    month: int | None = Field(default=None, ge=1, le=12)
    day: int | None = Field(default=None, ge=1, le=31)

    @model_validator(mode="after")
    def check_components(self):
        if self.day is not None and self.month is None:
            raise ValueError("A day requires a month")
        return self


class DateRange(Program):
    kind: Literal["range"]
    start: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    end: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")


class OffsetRange(Program):
    kind: Literal["offset_range"]
    lower: int
    upper: int
    unit: Literal["day", "week"]

    @model_validator(mode="after")
    def check_range(self):
        if self.lower > self.upper:
            raise ValueError("Offsets must be in increasing order")
        return self


class Duration(Program):
    kind: Literal["duration"]
    amount: int = Field(gt=0)
    unit: Unit


class Order(Program):
    kind: Literal["order"]
    relation: Literal["before", "after", "same_time"]


class Recurrence(Program):
    kind: Literal["recurrence"]
    interval: int = Field(gt=0)
    unit: Unit
    weekdays: list[Weekday] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_weekdays(self):
        if self.weekdays and (self.unit != "week" or len(set(self.weekdays)) != len(self.weekdays)):
            raise ValueError("Weekdays require a weekly recurrence and must be unique")
        return self


class Unknown(Program):
    kind: Literal["unknown"]
    reason: str = Field(min_length=1)


TemporalProgram = Annotated[
    Shift | Period | WeekdayInWeek | Absolute | DateRange | OffsetRange | Duration | Order | Recurrence | Unknown,
    Field(discriminator="kind"),
]

# Small exact-expression guard; all other languages/phrases use the typed model
# output. Never infer an anchor merely because a phrase is recognized.
_DAY = {"today": 0, "yesterday": -1, "tomorrow": 1, "day before yesterday": -2,
        "the day before yesterday": -2, "day after tomorrow": 2,
        "오늘": 0, "어제": -1, "그제": -2, "그저께": -2, "내일": 1, "모레": 2,
        "今日": 0, "昨日": -1, "明日": 1, "一昨日": -2, "明後日": 2,
        "昨天": -1, "前天": -2, "今天": 0, "明天": 1, "后天": 2, "後天": 2,
        "ayer": -1, "anteayer": -2, "hoy": 0,
        "hier": -1, "avant-hier": -2, "aujourd'hui": 0, "demain": 1}
_PERIOD = {}
for unit, expressions in {
    "week": (("last week", "지난주", "지난 주", "先週", "上周"),
             ("this week", "이번 주", "이번주", "今週"), ("next week", "다음 주", "다음주", "来週")),
    "month": (("last month", "지난달", "지난 달", "先月", "上个月", "el mes pasado"),
              ("this month", "이번 달", "今月"), ("next month", "다음 달", "来月")),
    "year": (("last year", "작년", "去年", "昨年"), ("this year", "올해", "今年"),
             ("next year", "내년", "来年")),
}.items():
    for offset, variants in zip((-1, 0, 1), expressions):
        for variant in variants:
            _PERIOD[variant] = (offset, unit)
# Chinese 明日/昨日 and Japanese date words have equivalent day semantics.
# Do not guard broad ambiguous phrases such as English 'last Friday' by choosing a convention.


def _key(expression):
    return " ".join(unicodedata.normalize("NFKC", expression).casefold().split())


def _guard(expression, program):
    key = re.sub(r"^(?:on|in|during)\s+", "", _key(expression))
    if program["kind"] == "unknown":
        return None
    if key in _DAY:
        if (program["kind"], program.get("offset"), program.get("unit")) != ("shift", _DAY[key], "day"):
            return "Common-expression check disagrees with the proposed day offset."
    if key in _PERIOD:
        if (program["kind"], program.get("offset"), program.get("unit")) != ("period", *_PERIOD[key]):
            return "Common-expression check disagrees with the proposed calendar period."
    if program["kind"] in {"duration", "recurrence", "order"}:
        return None
    if program["kind"] in {"absolute", "range"}:
        years = ({f"{program['year']:04d}"} if program["kind"] == "absolute" else
                 {program["start"][:4], program["end"][:4]})
        if not years.issubset(re.findall(r"(?<!\d)\d{4}(?!\d)", key)):
            return "An explicit calendar date requires the year in the original expression."
    # Check the source before choosing a date operation. An absolute date or
    # an invented interval must not bypass an ambiguous weekday/vagueness check.
    if (re.search(r"\b(?:few|several|couple|approximately|about|around|recently|sometime)\b", key)
            or re.search(r"며칠|몇\s*(?:일|주|달|개월|년)|얼마\s*전|최근", key)
            or key in {"最近", "数日前", "几天前", "the other day", "a while ago", "two weekends ago"}):
        return "Vague/approximate expression cannot establish calendar bounds."
    if (re.fullmatch(r"(?:(?:last|this|next)\s+)?(?:" + "|".join(WEEKDAYS) + r"|weekend)", key)
            or re.fullmatch(r"(?:(?:지난|저번|이번|다음)\s*)?(?:[월화수목금토일]요일|주말)", key)):
        return "Relative weekday or weekend wording is ambiguous."
    interval = _offset_range(key)
    if interval and (program["kind"], program.get("lower"), program.get("upper"), program.get("unit")) != (
            "offset_range", *interval):
        return "The stated range disagrees with the proposed relative interval."
    past = _past_offset(key)
    if past:
        exact, count, unit = past
        kind = "shift" if exact or unit == "day" else "period"
        if (program["kind"], program.get("offset"), program.get("unit")) != (kind, -count, unit):
            return "The proposed offset or precision disagrees with the literal expression."
    return None


def _shift(d, offset, unit):
    if unit in ("day", "week"):
        return d + timedelta(days=offset * (7 if unit == "week" else 1))
    total = d.year * 12 + d.month - 1 + offset * (12 if unit == "year" else 1)
    year, month0 = divmod(total, 12)
    month = month0 + 1
    return date(year, month, min(d.day, calendar.monthrange(year, month)[1]))


def _period(d, offset, unit):
    if unit == "day":
        value = _shift(d, offset, unit)
        return value, value
    if unit == "week":
        start = d - timedelta(days=d.weekday()) + timedelta(weeks=offset)
        return start, start + timedelta(days=6)
    if unit == "month":
        start = _shift(d.replace(day=1), offset, unit)
        return start, start.replace(day=calendar.monthrange(start.year, start.month)[1])
    year = d.year + offset
    return date(year, 1, 1), date(year, 12, 31)


def execute_program(expression, program, anchor_scope, report_date, anchor_time=None):
    """Compute inclusive day bounds, or preserve non-date semantics unresolved.

    program is a validated TemporalProgram model_dump(). No language model call.
    """
    anchor_time = anchor_time or {}
    anchor_start = report_date if anchor_scope == "report_date" else anchor_time.get("start") if anchor_scope == "fact" else None
    anchor_end = report_date if anchor_scope == "report_date" else anchor_time.get("end") if anchor_scope == "fact" else None
    result = {"expression": expression, "canonical_expression": program["canonical"],
              "program": program, "anchor_scope": anchor_scope,
              "anchor": anchor_start if anchor_start == anchor_end else None,
              "start": None, "end": None, "precision": "unknown", "ambiguous": False,
              "candidates": [], "note": "", "resolution_method": "typed_program"}

    def unresolved(note, method="typed_unresolved"):
        return {**result, "ambiguous": True, "note": note, "resolution_method": method}

    def resolved(start, end, precision, note):
        if end < start:
            return unresolved("Reversed bounds; no date asserted.")
        return {**result, "start": start.isoformat(), "end": end.isoformat(), "precision": precision, "note": note}

    conflict = _guard(expression, program)
    if conflict:
        return unresolved(conflict, "lexical_conflict")
    kind = program["kind"]
    if kind == "unknown":
        return unresolved(program["reason"])
    if kind in ("duration", "recurrence", "order"):
        return {**result, "note": "Temporal relationship retained; no exact event date or occurrence inferred.",
                "resolution_method": "symbolic_only", "ambiguous": kind == "order" and not anchor_start}
    try:
        if kind == "absolute":
            y, m, day = program["year"], program.get("month"), program.get("day")
            if day is not None:
                point = date(y, m, day)
                return resolved(point, point, "day", "Explicit date components.")
            if m is not None:
                return resolved(date(y, m, 1), date(y, m, calendar.monthrange(y, m)[1]), "month", "Explicit month.")
            return resolved(date(y, 1, 1), date(y, 12, 31), "year", "Explicit year.")
        if kind == "range":
            return resolved(date.fromisoformat(program["start"]), date.fromisoformat(program["end"]), "range", "Explicit inclusive date range.")
        if not anchor_start or not anchor_end:
            return unresolved("The proposed relative operation has no resolved anchor.")
        a, b = date.fromisoformat(anchor_start), date.fromisoformat(anchor_end)
        if kind == "shift":
            start, end = _shift(a, program["offset"], program["unit"]), _shift(b, program["offset"], program["unit"])
            return resolved(start, end, "day" if a == b else "range", "Date shift; month/year shifts clamp to last valid day. Anchor uncertainty retained.")
        if kind == "period":
            start, _ = _period(a, program["offset"], program["unit"])
            _, end = _period(b, program["offset"], program["unit"])
            return resolved(start, end, program["unit"] if a == b else "range", "Calendar period; ISO weeks start Monday.")
        if kind == "weekday":
            if a != b:
                return unresolved("Weekday selection requires a point anchor.")
            point = a - timedelta(days=a.weekday()) + timedelta(weeks=program["week_offset"], days=WEEKDAYS.index(program["weekday"]))
            return resolved(point, point, "day", "Weekday in an explicitly selected ISO calendar week.")
        if kind == "offset_range":
            return resolved(_shift(a, program["lower"], program["unit"]), _shift(b, program["upper"], program["unit"]), "range", "Explicit relative offset interval; not a point date.")
    except (ValueError, OverflowError, TypeError):
        return unresolved("Invalid calendar components or out-of-range arithmetic.")
    return unresolved("Unsupported operation.")


def resolve_session_times(facts, report_date, legacy_resolver):
    """Resolve a local dependency DAG without guessing global event identity.

    Missing/cyclic references remain unresolved. Existing payloads without a
    typed program keep the legacy resolver; no re-extraction is performed.
    """
    by_id = {fact["id"]: fact for fact in facts}
    pending = dict(by_id)
    completed = {}
    while pending:
        progress = False
        for fid, fact in list(pending.items()):
            raw = fact["event_time"]
            expression, scope = raw["expression"], raw["anchor"]
            program, target = raw.get("program"), raw.get("anchor_fact_id")
            if scope == "fact" and target in pending:
                continue
            if program is None:
                result = {**legacy_resolver(expression, report_date if scope == "report_date" else None),
                          "anchor_scope": scope, "resolution_method": "legacy_parser"}
                if expression:
                    result["note"] += " No typed program supplied; legacy parser used."
            else:
                result = execute_program(expression or "", program, scope, report_date, completed.get(target))
                # For independently understood phrases, reject disagreements rather
                # than silently trusting the model's proposed numbers or precision.
                if result["start"] and scope != "fact" and legacy_resolver is not None:
                    check = legacy_resolver(expression, report_date if scope == "report_date" else None)
                    if (check.get("note", "").startswith("Invalid calendar date")
                            or check.get("start") and
                            (check["start"], check["end"]) != (result["start"], result["end"])):
                        result.update(start=None, end=None, precision="unknown", ambiguous=True,
                                      resolution_method="lexical_conflict", note="Independent source parser disagrees with the typed bounds; both interpretations require review.")
            if scope == "fact":
                result["anchor_fact_id"] = target if target in by_id and target != fid else None
                if not result["anchor_fact_id"]:
                    result.update(start=None, end=None, precision="unknown", ambiguous=True,
                                  resolution_method="typed_unresolved", note="Missing or invalid local anchor fact.")
            completed[fid] = result
            del pending[fid]
            progress = True
        if not progress:
            for fid, fact in pending.items():
                raw = fact["event_time"]
                result = execute_program(raw["expression"] or "", raw.get("program") or {"kind": "unknown", "canonical": "unknown", "reason": "No program"}, "fact", report_date)
                result.update(start=None, end=None, precision="unknown", ambiguous=True,
                              anchor_fact_id=raw.get("anchor_fact_id") if raw.get("anchor_fact_id") in by_id and raw.get("anchor_fact_id") != fid else None,
                              resolution_method="typed_unresolved", note="Cyclic or unresolved temporal dependency.")
                completed[fid] = result
            break
    return completed
