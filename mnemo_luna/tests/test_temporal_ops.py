import unittest
from pydantic import TypeAdapter, ValidationError
from mnemo_luna.temporal_ops import TemporalProgram, execute_program, resolve_session_times


class TemporalProgramTests(unittest.TestCase):
    def run_program(self, expression, program, report="2026-12-15", scope="report_date", anchor=None):
        payload = TypeAdapter(TemporalProgram).validate_python(program).model_dump()
        return execute_program(expression, payload, scope, report, anchor)

    def test_multilingual(self):
        for expression, offset in [("어제", -1), ("그저께", -2), ("三日前", -3), ("昨天", -1), ("avant-hier", -2)]:
            with self.subTest(expression=expression):
                result = self.run_program(expression, {"kind": "shift", "canonical": "day offset", "offset": offset, "unit": "day"})
                self.assertEqual(result["start"], f"2026-12-{15+offset:02d}")
                self.assertEqual(result["expression"], expression)

    def test_conflicting_day_offset(self):
        result = self.run_program("그저께", {"kind": "shift", "canonical": "yesterday", "offset": -1, "unit": "day"})
        self.assertIsNone(result["start"])
        self.assertEqual(result["resolution_method"], "lexical_conflict")

    def test_month_interval_and_leap_year(self):
        result = self.run_program("지난달", {"kind": "period", "canonical": "last month", "offset": -1, "unit": "month"}, "2024-03-31")
        self.assertEqual((result["start"], result["end"], result["precision"]), ("2024-02-01", "2024-02-29", "month"))

    def test_period_not_shift(self):
        result = self.run_program("last month", {"kind": "shift", "canonical": "last month", "offset": -1, "unit": "month"})
        self.assertIsNone(result["start"])

    def test_next_week_friday(self):
        result = self.run_program("다음 주 금요일", {"kind": "weekday", "canonical": "Friday of next week", "week_offset": 1, "weekday": "friday"})
        self.assertEqual(result["start"], "2026-12-25")

    def test_ambiguous_weekday(self):
        result = self.run_program("last Friday", {"kind": "weekday", "canonical": "last Friday", "week_offset": -1, "weekday": "friday"})
        self.assertTrue(result["ambiguous"])
        self.assertIsNone(result["start"])

    def test_missing_anchor(self):
        result = self.run_program("어제", {"kind": "shift", "canonical": "yesterday", "offset": -1, "unit": "day"}, scope="unknown")
        self.assertIsNone(result["start"])

    def test_absolute_precision(self):
        result = self.run_program("2024년 2월", {"kind": "absolute", "canonical": "February 2024", "year": 2024, "month": 2}, scope="unknown")
        self.assertEqual((result["start"], result["end"], result["precision"]), ("2024-02-01", "2024-02-29", "month"))

    def test_invalid_calendar(self):
        result = self.run_program("February 31", {"kind": "absolute", "canonical": "February 31", "year": 2024, "month": 2, "day": 31})
        self.assertIsNone(result["start"])

    def test_offset_interval(self):
        result = self.run_program("2–3일 전", {"kind": "offset_range", "canonical": "two to three days ago", "lower": -3, "upper": -2, "unit": "day"})
        self.assertEqual((result["start"], result["end"], result["precision"]), ("2026-12-12", "2026-12-13", "range"))

    def test_vague_expression(self):
        result = self.run_program("며칠 전", {"kind": "shift", "canonical": "a few days ago", "offset": -3, "unit": "day"})
        self.assertIsNone(result["start"])

    def test_symbolic_types(self):
        for expr, program in [("3년 동안", {"kind": "duration", "canonical": "for three years", "amount": 3, "unit": "year"}), ("매주 월요일", {"kind": "recurrence", "canonical": "every Monday", "interval": 1, "unit": "week", "weekdays": ["monday"]}), ("졸업 후", {"kind": "order", "canonical": "after graduation", "relation": "after"})]:
            with self.subTest(expr=expr):
                result = self.run_program(expr, program)
                self.assertIsNone(result["start"])
                self.assertEqual(result["resolution_method"], "symbolic_only")

    def test_dependency_and_range(self):
        program = {"kind": "shift", "canonical": "two days before the interview", "offset": -2, "unit": "day"}
        result = self.run_program("면접 이틀 전", program, scope="fact", anchor={"start": "2026-12-18", "end": "2026-12-20"})
        self.assertEqual((result["start"], result["end"], result["precision"]), ("2026-12-16", "2026-12-18", "range"))
        a = {"id": "f1", "event_time": {"expression": "면접 이틀 전", "anchor": "fact", "anchor_fact_id": "f2", "program": program}}
        b = {"id": "f2", "event_time": {"expression": "2026-12-18", "anchor": "unknown", "program": {"kind": "absolute", "canonical": "December 18, 2026", "year": 2026, "month": 12, "day": 18}}}
        self.assertEqual(resolve_session_times([a, b], "2026-12-15", None)["f1"]["start"], "2026-12-16")
        b["event_time"] = {"expression": "two days after", "anchor": "fact", "anchor_fact_id": "f1", "program": {**program, "offset": 2}}
        self.assertTrue(all(x["start"] is None for x in resolve_session_times([a, b], "2026-12-15", None).values()))
        self.assertIsNone(resolve_session_times([a], "2026-12-15", None)["f1"]["start"])

    def test_independent_parser_disagreement(self):
        f = {"id": "f1", "event_time": {"expression": "2026-12-18", "anchor": "unknown", "program": {"kind": "absolute", "canonical": "wrong date", "year": 2026, "month": 12, "day": 19}}}
        result = resolve_session_times([f], "2026-12-15", lambda *args: {"start": "2026-12-18", "end": "2026-12-18"})["f1"]
        self.assertIsNone(result["start"])
        self.assertEqual(result["resolution_method"], "lexical_conflict")

    def test_strict_operation_shapes(self):
        adapter = TypeAdapter(TemporalProgram)
        for bad in ({"kind": "shift", "canonical": "yesterday", "offset": "-1", "unit": "day"}, {"kind": "shift", "canonical": "yesterday", "offset": -1, "unit": "hours"}, {"kind": "absolute", "canonical": "date", "year": 2026, "day": 15}, {"kind": "offset_range", "canonical": "bad range", "lower": 2, "upper": 1, "unit": "day"}):
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                adapter.validate_python(bad)


if __name__ == "__main__":
    unittest.main()
