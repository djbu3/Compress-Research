"""Write a genuine v0.3 SQLite journal with synthetic sources and mock transports."""

import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from belief.io_utils import inputs, records

try:
    from mnemo_luna import Config
except ModuleNotFoundError as exc:
    if exc.name != "mnemo_luna":
        raise
    raise unittest.SkipTest("Install the sibling mnemo_luna package for bridge tests") from exc

from mnemo_luna.locomo_live import JUDGE_FILE, load_locomo, run
from mnemo_luna.transport import Completion

from belief.mnemo import _increments, export


class Fake:
    def __init__(self):
        self.receipts = []

    def complete(self, cfg, messages, *, stage, json_mode=False):
        fake = {
            "extract": {"entities": [], "facts": [], "summary": None},
            "answer": "READER_ONLY",
            "judge": {"label": "WRONG"},
            "distill": {
                "task": "recall",
                "related": [],
                "missing": [],
                "conflicts": [],
                "direct": [{"claim": "Luna citation", "source_ids": ["S1::turn:D1%3A1"]}],
            },
        }
        value = fake[stage]
        receipt = dict(
            stage=stage,
            http_requests=1,
            status="ok",
            request_sha256="synthetic",
            generation_id="mock",
            returned_model=cfg.model,
            finish_reason="stop",
        )
        self.receipts.append(receipt)
        return Completion(json.dumps(value) if json_mode else value, receipt)


class JournalBridge(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.data, self.bank = root / "dataset.json", root / "bank"
        self.out = root / "new"
        self.sql = self.bank / "private.sqlite3"
        convo = {
            "session_1_date_time": "1:30 pm on 08 May, 2023",
            "session_1": [
                {
                    "speaker": "Alice",
                    "dia_id": "D1:1",
                    "text": "Blue box",
                    "blip_caption": "rectangular box",
                },
                {"speaker": "Bob", "dia_id": "D1:2", "text": "Hello!"},
            ],
            "session_2_date_time": "1:40 pm on 09 May, 2023",
            "session_2": [{"speaker": "Bob", "dia_id": "D2:1", "text": "Green box"}],
        }
        self.data.write_text(
            json.dumps(
                [
                    {
                        "sample_id": "conv-49",
                        "conversation": convo,
                        "qa": [
                            {
                                "category": 1,
                                "question": "Which box?",
                                "answer": "EVAL_ONLY",
                                "evidence": ["D1:1"],
                            },
                            {"category": 5, "question": "Excluded?"},
                        ],
                    }
                ]
            )
        )
        cfg = Config.from_dict(
            {
                "use_distill": True,
                "pipeline": {"compiler": True, "structured_brief": True, "lexical": True},
            }
        )
        with patch(
            "mnemo_luna.locomo_live.CachedEmbedder.embed",
            lambda encoder, texts: [[float(len(t)), 1.0] for t in texts],
        ):
            run(
                load_locomo(self.data),
                cfg,
                ["strict", "complete"],
                2,
                cfg.reader,
                JUDGE_FILE.read_text(),
                self.bank,
                workers=1,
                factory=Fake,
            )

    def test_raw_control(self):
        from belief.raw import export as raw_export

        with patch("httpx.Client", side_effect=AssertionError("network")):
            summary = raw_export(self.data, self.out)
        self.assertEqual(summary["protocol"], "raw-lexical-v03")
        (row,) = inputs(self.out / "inputs.jsonl")
        self.assertIn("Blue box", str(row))
        self.assertNotIn("EVAL_ONLY", str(row))
        before = summary["inputs"]
        self.data.write_text(
            self.data.read_text().replace("EVAL_ONLY", "changed").replace('["D1:1"]', '["D2:1"]')
        )
        self.assertEqual(raw_export(self.data, self.out.parent / "next")["inputs"], before)

    def test_source_replay(self):
        before = self.sql.read_bytes()
        with patch("httpx.Client", side_effect=AssertionError("network")):
            counts = export(self.data, [self.bank], self.out)
            plus = self.out.parent / "plus"
            export(self.data, [self.bank], plus, repeat=1, with_brief=True)
        self.assertEqual(before, self.sql.read_bytes())
        self.assertEqual(counts["steps"], 2)
        self.assertEqual(
            records(self.out / "targets.jsonl"), [{"id": "conv-49:0", "gold": "EVAL_ONLY"}]
        )
        (source,) = inputs(self.out / "inputs.jsonl")
        (brief,) = inputs(plus / "inputs.jsonl")
        self.assertEqual(source, dict(brief, initial=""))
        self.assertIn("Luna citation", brief["initial"])
        self.assertNotIn("EVAL_ONLY", str(brief))
        self.assertNotIn("READER_ONLY", str(brief))
        self.assertIn("2023-05-08 Alice", source["memories"][0])
        self.assertIn("rectangular box", source["memories"][0])
        self.assertIn("Green box", source["memories"][1])
        with self.assertRaises(FileExistsError):
            export(self.data, [self.bank], self.out)

    def test_reject_wrong_data_repeat_and_overlap(self):
        for banks, repeat in (([self.bank, self.bank], 0), ([self.bank], 2)):
            with self.assertRaises(ValueError):
                export(self.data, banks, self.out, repeat)
        self.data.write_text(self.data.read_text().replace("Blue", "Red"))
        with self.assertRaisesRegex(ValueError, "manifest"):
            export(self.data, [self.bank], self.out)

    def test_reject_damaged_evidence_and_missing_brief(self):
        with closing(sqlite3.connect(self.sql)) as db:
            db.execute("DELETE FROM cache WHERE namespace='responses'")
            db.commit()
            with self.assertRaisesRegex(ValueError, "responses"):
                export(self.data, [self.bank], self.out, with_brief=True)
            db.execute(
                "UPDATE cache SET payload=replace(payload,'Blue','Red') WHERE namespace='evidence'"
            )
            db.commit()
            with self.assertRaisesRegex(ValueError, "evidence/answer"):
                export(self.data, [self.bank], self.out)

    def test_source_integrity(self):
        b = {
            "trace": {"retrieval_mode": "hybrid_rrf", "compiler": True, "source_count": 1},
            "sources": [{"id": "T", "speaker": "Alice"}],
        }
        with self.assertRaisesRegex(ValueError, "source"):
            _increments(b, {"T": {"id": "T", "speaker": "Bob"}})
