"""Calendar checks use the production extraction validator, including the legacy cross-check."""
import unittest

from mnemo_luna.demo import extraction_fixture
from mnemo_luna.schema import normalize_turns, validate_extraction
from mnemo_luna.temporal import normalize_event_time


def stored_time(expression, program, report_date="2026-12-15", scope="report_date"):
    turns = normalize_turns([{"speaker": "Joo", "content": expression}], "demo")
    payload = extraction_fixture()
    fact = payload["facts"][0]
    fact.update(object_entity=None, text="Source event", event_time={
        "expression": expression, "anchor": scope, "program": {"canonical": "gloss", **program}},
        evidence=[{"source_id": turns[0]["id"], "quote": expression}])
    payload.update(entities=payload["entities"][:1], facts=[fact], summary={"text": "", "evidence": []})
    return validate_extraction(payload, turns, "demo", report_date)["facts"][0]["event_time"]


class CalendarRegressions(unittest.TestCase):
    def test_absolute_dates_do_not_fill_a_missing_year_or_rewrite_invalid_dates(self):
        for expression in ("May 5", "5월 5일", "2024-02-30", "May 5, 2023"):
            t = stored_time(expression, {"kind":"absolute", "year":2024, "month":5, "day":5})
            self.assertIsNone(t["start"], expression)
            self.assertTrue(t["ambiguous"])

    def test_exact_month_and_year_offsets(self):
        for expression, unit, anchor, expected in (
            ("exactly one month ago", "month", "2026-12-15", "2026-11-15"),
            ("exactly 1 month ago", "month", "2024-03-31", "2024-02-29"),
            ("정확히 한 달 전", "month", "2023-03-31", "2023-02-28"),
            ("정확히 1개월 전", "month", "2024-01-31", "2023-12-31"),
            ("exactly a year ago", "year", "2024-02-29", "2023-02-28"),
            ("정확히 1년 전", "year", "2024-02-29", "2023-02-28"),
        ):
            with self.subTest(expression=expression):
                program = {"kind": "shift", "unit": unit, "offset": -1}
                for t in (stored_time(expression, program, anchor), normalize_event_time(expression, anchor)):
                    self.assertEqual((t["start"], t["end"], t["precision"]), (expected, expected, "day"))

    def test_month_and_year_offsets_without_exact_retain_period(self):
        for expression, unit, start, end in (
            ("one month ago", "month", "2024-02-01", "2024-02-29"),
            ("한 달 전", "month", "2024-02-01", "2024-02-29"),
            ("1년 전", "year", "2023-01-01", "2023-12-31"),
            ("a year ago", "year", "2023-01-01", "2023-12-31"),
        ):
            with self.subTest(expression=expression):
                program = {"kind": "period", "unit": unit, "offset": -1}
                t = stored_time(expression, program, "2024-03-31")
                self.assertEqual((t["start"], t["end"], t["precision"]), (start, end, unit))
                wrong = stored_time(expression, {**program, "kind": "shift"})
                self.assertIsNone(wrong["start"])

    def test_missing_anchor_and_wrong_offset_stay_unresolved(self):
        program = {"kind": "shift", "unit": "month", "offset": -1}
        for t in (stored_time("exactly one month ago", program, None),
                  stored_time("정확히 한 달 전", program, scope="unknown"),
                  stored_time("정확히 한 달 전", {**program, "offset": 1}),
                  stored_time("exactly one month ago", program, "0001-01-01")):
            self.assertIsNone(t["start"])
            self.assertTrue(t["ambiguous"])

    def test_vague_or_ambiguous_expression_blocks_every_date_producing_operation(self):
        for expression in ("며칠 전", "며칠전", "몇 주 후", "a few days ago", "a couple weeks ago",
                           "last Friday", "on next Friday", "this weekend", "저번 금요일"):
            for program in (
                {"kind": "offset_range", "lower": -4, "upper": -2, "unit": "day"},
                {"kind": "range", "start": "2026-12-11", "end": "2026-12-13"},
                {"kind": "absolute", "year": 2026, "month": 12, "day": 11},
                {"kind": "weekday", "week_offset": -1, "weekday": "friday"},
                {"kind": "period", "unit": "week", "offset": -1},
                {"kind": "shift", "unit": "day", "offset": -3},
            ):
                with self.subTest(expression=expression, kind=program["kind"]):
                    t = stored_time(expression, program)
                    self.assertEqual((t["start"], t["end"], t["precision"]), (None, None, "unknown"))
                    self.assertTrue(t["ambiguous"])
                    self.assertEqual(t["expression"], expression)

    def test_explicit_interval_retains_bounds_and_direction(self):
        for expression in ("2–3일 전", "2~3일 전", "2-3 days ago", "two to three days ago"):
            with self.subTest(expression=expression):
                program = {"kind": "offset_range", "lower": -3, "upper": -2, "unit": "day"}
                t = stored_time(expression, program)
                self.assertEqual((t["start"], t["end"], t["precision"]),
                                 ("2026-12-12", "2026-12-13", "range"))
                self.assertIsNone(stored_time(expression, {**program, "lower": -4})["start"])
                self.assertIsNone(stored_time(expression, {**program, "lower": 2, "upper": 3})["start"])

    def test_explicit_week_scope_still_allowed(self):
        t = stored_time("다음 주 금요일", {"kind": "weekday", "week_offset": 1, "weekday": "friday"})
        self.assertEqual(t["start"], "2026-12-25")


if __name__ == "__main__":
    unittest.main()
