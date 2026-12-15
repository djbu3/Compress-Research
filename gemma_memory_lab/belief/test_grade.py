"""No real judge or credentials. Exercise the offline plan and resumable label boundary."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from belief.io_utils import digest, records, sha, write_json, write_jsonl

try:
    from belief import grade
except ModuleNotFoundError as exc:
    if exc.name != "mnemo_luna":
        raise
    raise unittest.SkipTest("Install sibling mnemo_luna to exercise the judge") from exc

from mnemo_luna.transport import APIError, Completion


class FreeResponseJudge(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        data = Path(root.name)
        traces = data / "traces"
        self.tpl = data / "mock.txt"
        self.tpl.write_text("{question} :: {gold_answer} :: {generated_answer}")
        self.dest = data / "grades"
        self.args = data, traces, self.tpl, self.dest
        write_jsonl(
            data / "inputs.jsonl",
            [
                dict(
                    id="q",
                    group="g",
                    choices=[],
                    initial="",
                    question="What?",
                    memories=["PRIVATE SOURCE"] * 5,
                )
            ],
        )
        write_jsonl(data / "targets.jsonl", [dict(id="q", gold="expected")])
        self.pred = traces / "predictions.jsonl"
        preds = [dict(text=ans, status="ok") for ans in ("a", "a", "b", "c", "d")]
        write_jsonl(self.pred, [dict(id="q", predictions=preds + [dict(text="", status="length")])])
        manifest = dict(rows=1, mode="free", inputs=sha(data / "inputs.jsonl"))
        write_json(traces / "manifest.json", manifest)
        write_json(
            traces / "complete.json",
            dict(
                rows={"q": "checksum"},
                manifest=digest(manifest),
                predictions=sha(self.pred),
                failures=1,
            ),
        )

    @patch("belief.grade.resolve_api_key")
    @patch("belief.grade.ChatClient.complete")
    def test_dry_resume_invalid_and_deduplication(self, invoke, key):
        with patch.object(grade, "TEMPLATE_SHA", sha(self.tpl)):
            plan = grade.grade(*self.args)
            self.assertEqual(plan["distinct_judge_requests"], 4)
            self.assertFalse(self.dest.exists())
            invoke.assert_not_called()
            key.assert_not_called()
            invoke.side_effect = [
                Completion('{"label":"CORRECT"}', {}),
                Completion('{"label":"WRONG"}', {}),
                Completion("invalid", {}),
                APIError("simulated"),
            ]
            result = grade.grade(*self.args, live=True)
            self.assertEqual(result["failures"], 3)
            self.assertEqual(grade.grade(*self.args, live=True)["new_calls"], 0)
            self.assertEqual(invoke.call_count, 4)
            self.assertNotIn("PRIVATE SOURCE", str(invoke.call_args_list))
            (row,) = records(self.dest / "grades.jsonl")
            self.assertEqual(row["correct"], [1, 1, 0, 0, 0, 0])
            self.assertEqual(
                row["status"], ["ok", "ok", "ok", "judge_invalid", "judge_api_error", "length"]
            )
            self.assertEqual(row["trace_sha"], sha(self.pred.parent / "complete.json"))
            cache = next((self.dest / "cache").glob("*.json"))
            damaged = json.loads(cache.read_text())
            damaged["result"]["correct"] = 9
            write_json(cache, damaged)
            with self.assertRaisesRegex(ValueError, "checkpoint"):
                grade.grade(*self.args, live=True)

    def test_integrity_before_calls(self):
        with self.assertRaisesRegex(ValueError, "template"):
            grade.grade(*self.args, live=True)
        with patch.object(grade, "TEMPLATE_SHA", sha(self.tpl)):
            self.pred.write_text(self.pred.read_text().replace('"a"', '"x"'))
            with self.assertRaisesRegex(ValueError, "traces"):
                grade.grade(*self.args, live=True)
