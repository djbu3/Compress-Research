"""Only invented LoCoMo-shaped data, without private benchmark files."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from mnemo_luna.locomo import _evidence, evaluate, load_locomo
from mnemo_luna.history import HistoryIndex


def sample(uid="conv-41"):
    return {
        "sample_id": uid,
        "session_summary": "LABEL",
        "observation": "LABEL",
        "conversation": {
            "session_2_date_time": "8:00 pm on 3 January, 2024",
            "session_2": [{"dia_id": "D2:1", "text": "We revised the drawing.", "speaker": "Jo"}],
            "session_1_date_time": "8:00 am on 2 January, 2024",
            "session_1": [
                {"dia_id": "D1:1", "speaker": "Lee", "text": "Here is a drawing.",
                 "query": "LABEL", "blip_caption": "sketch of a turtle", "img_url": "LABEL"},
            ],
        },
        "qa": [
            {"question": "Which drawing?", "category": 1, "answer": "LABEL",
             "evidence": ["D1:1", "D2:1"]},
            {"question": "Adversary", "category": 5, "adversarial_answer": "LABEL", "evidence": []},
            {"question": "How many turtles?", "category": 4, "answer": 1, "evidence": ["D9:1"]},
        ],
    }


class LocomoTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.data = Path(directory.name) / "small.json"
        self.write([sample(), sample("conv-30")])

    def write(self, rows):
        self.data.write_text(json.dumps(rows), encoding="utf-8")

    def test_loader_whitelist_and_split(self):
        self.assertEqual(len(load_locomo(self.data, "all")), 2)
        row, = load_locomo(self.data)
        self.assertEqual(load_locomo(self.data, "reserved"), load_locomo(self.data, "conv-30"))
        self.assertEqual(row["user_id"], "conv-41")
        self.assertNotIn("LABEL", json.dumps(row["sessions"]))
        first, second = row["sessions"]
        self.assertEqual(first["reported_at"], "2024-01-02")
        self.assertEqual(second["session_id"], "S2")
        self.assertEqual(first["messages"][0]["blip_caption"], "sketch of a turtle")
        q, other = row["questions"]
        self.assertEqual(q["evidence"], ["S1::turn:D1%3A1", "S2::turn:D2%3A1"])
        self.assertEqual(other["evidence"], [])
        self.assertEqual(other["gold"], "1")
        self.assertEqual(other["qid"], "conv-41:2")

    def test_strict_evidence_normalization(self):
        lookup = {"D2:3": "x", "D3:1": "y"}
        self.assertEqual(_evidence(["D2:03; D:3:1 D2:3"], lookup), (["x","y"], "normalized"))
        self.assertEqual(_evidence(["D2:3", "D"], lookup), ([], "malformed"))
        self.assertEqual(_evidence(["D3:1", "D3:3"], lookup), ([], "missing_turn"))
        self.assertEqual(_evidence([], lookup), ([], "empty"))

    def test_history_proxy_before_questions_and_aggregate_only(self):
        seen = []
        real = HistoryIndex.select

        def record(index, sid, **kwargs):
            seen.append((sid, list(index.docs)))
            return real(index, sid, **kwargs)

        with patch.object(HistoryIndex, "select", record):
            report = evaluate(self.data)
        self.assertEqual([call[0] for call in seen], ["S1", "S2"])
        self.assertNotIn("LABEL", json.dumps(seen))
        self.assertNotIn("Which drawing?", json.dumps(seen))
        self.assertNotIn("turtle", json.dumps(report))
        self.assertFalse(report["answer_accuracy_measured"])
        summary = report["summary"]
        self.assertEqual(summary["total"]["eligible_questions"], 2)
        self.assertEqual(summary["evidence_labels"]["missing_turn"], 1)
        self.assertEqual(summary["expanded"]["questions"], 1)
        self.assertEqual(summary["prior_proxy"]["candidate_complete"], 1)
        self.assertEqual(summary["matched"]["candidate_sources"], summary["matched"]["control_sources"])

    def test_invalid_history(self):
        data = sample()
        duplicate = deepcopy(data)
        duplicate["conversation"]["session_2"][0]["dia_id"] = "D1:1"
        self.write([duplicate])
        with self.assertRaises(ValueError):
            load_locomo(self.data)
        self.write([data, data])
        with self.assertRaises(ValueError):
            load_locomo(self.data)
        data["conversation"]["session_2_date_time"] = "8:00 pm on 1 January, 2024"
        self.write([data])
        with self.assertRaises(ValueError):
            load_locomo(self.data)

    def test_factorial_has_one_shared_source_count_and_consistent_effects(self):
        results = evaluate(self.data, variant="factorial")["summary"]
        variants = [v for k,v in results.items() if k.startswith("common_")]
        self.assertEqual(len(variants), 6)
        self.assertEqual(len({v[k] for v in variants for k in ("candidate_sources","control_sources")}), 1)
        self.assertEqual(results["common_lexical"]["candidate_complete"],
                         results["common_compiler_given_lexical"]["control_complete"])
        self.assertEqual(results["common_combined"]["candidate_complete"],
                         results["common_compiler_given_lexical"]["candidate_complete"])


if __name__ == "__main__":
    unittest.main()
