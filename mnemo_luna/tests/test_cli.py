import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from mnemo_luna.cli import _sessions, main
from mnemo_luna.config import Config
from mnemo_luna.demo import MESSAGES


class CLITests(unittest.TestCase):
    def capture(self, args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(args)
        return out.getvalue()

    def test_offline_demo_is_explicit_and_needs_no_key(self):
        with patch.dict(os.environ, {}, clear=True):
            result = json.loads(self.capture(["demo", "--offline"]))
        self.assertIn("OFFLINE FIXTURE", result["mode"])
        self.assertEqual(result["ingestion"]["generation_requests"], 0)
        self.assertIn("2027-01-01 to 2027-01-31", result["context"])
        self.assertIn("corrects", result["context"])
        self.assertNotIn("answer", result)

    def test_legacy_adapter_ignores_derived_cards_and_evaluation_labels(self):
        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / "sessions.json"
            source.write_text(json.dumps([{"session": "S1", "session_date": "2024-02-01",
                                           "turns": MESSAGES, "facts": [{"text": "FALSE_UPDATE_CARD"}],
                                           "summary": "GOLD_CANARY", "metadata": {"gold": "SECRET"}}]))
            rows = list(_sessions(str(source)))
            self.assertEqual(rows, [(MESSAGES, "S1", "2024-02-01")])
            config = Path(td) / "config.json"
            config.write_text(json.dumps({"embeddings": {"enabled": False},
                                          "storage": {"path": str(Path(td) / "test.sqlite3")}}))
            result = json.loads(self.capture(["--config", str(config), "migrate", "--user", "u", "--sessions", str(source)]))
            self.assertEqual(result["failed"], 0)
            self.assertEqual(result["sessions"][0]["generation_requests"], 0)
            text = self.capture(["--config", str(config), "context", "--user", "u", "--question", "notebooks"])
            self.assertIn("Correction:", text)
            self.assertNotIn("FALSE_UPDATE_CARD", text)
            self.assertNotIn("GOLD_CANARY", text)

    def test_bank_items_are_not_misrepresented_as_original_sessions(self):
        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / "bank.json"
            source.write_text(json.dumps([{"memory": "synthetic derived card", "metadata": {}}]))
            with self.assertRaises(ValueError):
                list(_sessions(str(source)))

    def test_shipped_profiles_have_requested_models_and_modes(self):
        root = Path(__file__).resolve().parents[1]
        for name in ("openrouter", "single_answer", "bm25_only", "bge.example"):
            with self.subTest(name=name):
                cfg = Config.from_dict(json.loads((root / "configs" / (name + ".json")).read_text()))
                self.assertEqual(cfg.extractor.model, "openai/gpt-6-luna")
                self.assertEqual(cfg.distiller.model, "openai/gpt-6-luna")
                self.assertEqual(cfg.reader.model, "openai/gpt-4o-mini")
        self.assertFalse(Config.from_dict(json.loads((root / "configs/single_answer.json").read_text())).use_distill)
        self.assertTrue(Config.from_dict(json.loads((root / "configs/openrouter.json").read_text())).use_distill)

    def test_string_flags_are_not_silently_truthy(self):
        for cfg in ({"embeddings": {"enabled": "false"}}, {"reader": {"trust_env": "false"}},
                    {"retrieval": {"k": True}}, {"embeddings": {"dims": 3.5}}):
            with self.subTest(cfg=cfg), self.assertRaises(ValueError):
                Config.from_dict(cfg)

    def test_comparison_plan_needs_no_credential_or_network(self):
        root = Path(__file__).resolve().parents[1]
        with patch.dict(os.environ, {}, clear=True), patch("mnemo_luna.transport.ChatClient.complete", side_effect=AssertionError("Unexpected network")):
            result = json.loads(self.capture([
                "compare", "--panel", str(root / "examples/semantic_panel.json"),
                "--prepare-only", "--repeats", "3", "--no-distill"]))
        self.assertEqual(result["questions"], 8)
        self.assertEqual(result["planned_answer_rows"], 48)
        self.assertEqual(result["generation_calls_per_answer_attempt"], 1)
        self.assertFalse(result["accuracy_verified"])


if __name__ == "__main__":
    unittest.main()
