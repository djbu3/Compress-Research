import unittest

from mnemo_luna.temporal import normalize_event_time, validate_report_date


class TemporalTests(unittest.TestCase):
    def test_last_month_preserves_calendar_interval(self):
        actual = normalize_event_time("last month", "2024-03-31")
        self.assertEqual((actual["start"], actual["end"], actual["precision"]),
                         ("2024-02-01", "2024-02-29", "month"))

    def test_last_year_does_not_invent_month_or_day(self):
        actual = normalize_event_time("last year", "2024-02-29")
        self.assertEqual((actual["start"], actual["end"], actual["precision"]),
                         ("2023-01-01", "2023-12-31", "year"))

    def test_week_bounds_keep_full_week(self):
        actual = normalize_event_time("last week", "2024-01-03")
        self.assertEqual((actual["start"], actual["end"], actual["precision"]),
                         ("2023-12-25", "2023-12-31", "week"))

    def test_weekend_not_mistaken_for_week(self):
        actual = normalize_event_time("last weekend", "2024-01-03")
        self.assertTrue(actual["ambiguous"])
        self.assertIsNone(actual["start"])
        self.assertEqual(actual["candidates"], ["2023-12-30", "2023-12-31"])

    def test_relative_weekdays_never_assert_a_calendar_convention(self):
        for expr in ("last Friday", "next Friday", "this Friday", "last Saturday"):
            with self.subTest(expr=expr):
                actual = normalize_event_time(expr, "2024-05-06")
                self.assertTrue(actual["ambiguous"])
                self.assertIsNone(actual["start"])
                self.assertEqual(actual["precision"], "unknown")
                self.assertTrue(actual["candidates"])

    def test_relative_day_requires_report_date(self):
        self.assertEqual(normalize_event_time("yesterday", "2024-03-01")["start"], "2024-02-29")
        unknown = normalize_event_time("yesterday", None)
        self.assertTrue(unknown["ambiguous"])
        self.assertIsNone(unknown["start"])

    def test_absolute_date_does_not_need_anchor(self):
        for expr in ("2024-05-07", "May 7, 2024", "7 May 2024", "on May 7th, 2024", "2024년 5월 7일"):
            with self.subTest(expr=expr):
                actual = normalize_event_time(expr, None)
                self.assertEqual(actual["start"], "2024-05-07")
                self.assertEqual(actual["end"], "2024-05-07")
                self.assertFalse(actual["ambiguous"])

    def test_absolute_month_year_precision(self):
        for expr in ("May 2024", "2024-05", "2024년 5월"):
            with self.subTest(expr=expr):
                actual = normalize_event_time(expr, "2026-12-14")
                self.assertEqual((actual["start"], actual["end"]), ("2024-05-01", "2024-05-31"))
                self.assertEqual(actual["precision"], "month")
        actual = normalize_event_time("2024", None)
        self.assertEqual((actual["start"], actual["end"]), ("2024-01-01", "2024-12-31"))

    def test_vague_quantities_not_converted_to_three(self):
        for expr in ("a few days ago", "several months ago", "a couple weeks ago", "recently", "two weekends ago"):
            with self.subTest(expr=expr):
                actual = normalize_event_time(expr, "2024-05-07")
                self.assertTrue(actual["ambiguous"])
                self.assertIsNone(actual["start"])
                self.assertEqual(actual["candidates"], [])

    def test_relative_offsets_retain_stated_precision(self):
        self.assertEqual(normalize_event_time("two days ago", "2024-05-07")["start"], "2024-05-05")
        self.assertEqual(normalize_event_time("two months ago", "2024-05-07")["start"], "2024-03-01")
        self.assertEqual(normalize_event_time("two months ago", "2024-05-07")["end"], "2024-03-31")
        self.assertEqual(normalize_event_time("two years ago", "2024-05-07")["precision"], "year")
        self.assertEqual(normalize_event_time("two weeks ago", "2024-05-07")["precision"], "week")
        self.assertEqual(normalize_event_time("exactly two weeks ago", "2024-05-07")["start"], "2024-04-23")

    def test_no_time_does_not_inherit_report_date(self):
        actual = normalize_event_time(None, "2024-05-07")
        self.assertEqual(actual["anchor"], "2024-05-07")
        self.assertIsNone(actual["start"])
        self.assertIsNone(actual["end"])

    def test_range_and_impossible_date(self):
        actual = normalize_event_time("from 2024-05-01 to 2024-05-03", None)
        self.assertEqual((actual["start"], actual["end"], actual["precision"]),
                         ("2024-05-01", "2024-05-03", "range"))
        for expr in ("2024-02-31", "February 31, 2024", "from 2024-05-03 to 2024-05-01"):
            with self.subTest(expr=expr):
                actual = normalize_event_time(expr, "2024-05-07")
                self.assertTrue(actual["ambiguous"])
                self.assertIsNone(actual["start"])

    def test_unsupported_expressions_remain_original(self):
        for expr in ("May", "for three years now", "after the conference", "May 3 and May 6"):
            with self.subTest(expr=expr):
                actual = normalize_event_time(expr, "2024-05-07")
                self.assertEqual(actual["expression"], expr)
                self.assertIsNone(actual["start"])

    def test_invalid_report_anchor_is_rejected(self):
        for value in ("2024-13-01", "May 7, 2024", "2024-5-7", "2024-05-07T01:00:00Z", ""):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    validate_report_date(value)


if __name__ == "__main__":
    unittest.main()
