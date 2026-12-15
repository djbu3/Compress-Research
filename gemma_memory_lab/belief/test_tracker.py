"""Regression tests for layer indexing, prompt leakage and score semantics."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch

from belief.collect import answer, load_model, observe, verify
from belief.controlled import generate
from belief.io_utils import inputs, write_jsonl
from belief.panel import supervision
from belief.tracker import ARMS, Tracker, features
from belief.train import predict, score


class HookTests(unittest.TestCase):
    def test_block_alignment_cleanup_and_free_generation(self):
        torch.manual_seed(17)
        tokenizer, model, identity = load_model(None, "cpu", True)
        self.assertTrue(identity["model"].startswith("SMOKE_ONLY"))
        self.assertFalse(any(p.requires_grad for p in model.parameters()))
        ids = (3, 6, 77)
        layers = (24, 30, 36)
        h, stats, decision, pooled = observe(model, ids, layers, (3, 4))
        self.assertIn(decision, [0, 1])
        self.assertEqual(stats.shape, (3,))
        self.assertEqual(pooled.shape, (32,))
        x = torch.tensor([ids])
        with torch.no_grad():
            out = model(
                input_ids=x,
                attention_mask=torch.ones_like(x),
                use_cache=False,
                output_hidden_states=True,
                logits_to_keep=1,
            )
        for i, k in enumerate(layers):
            np.testing.assert_allclose(h[i], out.hidden_states[k][0, -1].numpy(), atol=1e-6)
        blocks = model.model.language_model.layers
        # Transformers keeps its own instrumentation hooks on these layers.
        original = [tuple(b._forward_hooks) for b in blocks]
        observe(model, ids, (30,), ())
        self.assertEqual([tuple(b._forward_hooks) for b in blocks], original)
        with self.assertRaises(ValueError):
            observe(model, ids, (30, 43), ())
        self.assertEqual([tuple(b._forward_hooks) for b in blocks], original)
        model.generation_config.eos_token_id = None
        self.assertEqual(answer(model, tokenizer, ids, 2), {"status": "length", "text": ""})

    def test_reject_damaged_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "chat_template.jinja").write_text("modified")
            with self.assertRaisesRegex(ValueError, "Checkpoint mismatch"):
                verify(path)


class ProbeTests(unittest.TestCase):
    def test_no_future_information_any_arm(self):
        torch.manual_seed(18)
        a = {
            k: torch.randn(6, d)
            for k, d in (("global_h", 8), ("local_h", 8), ("pooled", 8), ("stats", 3))
        }
        b = {k: torch.cat([v[:4], torch.randn_like(v[4:])]) for k, v in a.items()}
        for arm in ARMS:
            with self.subTest(arm=arm):
                u, v = features(arm, a), features(arm, b)
                net = Tracker(arm, u.size(-1), 8).eval()
                torch.testing.assert_close(net(u[None])[:, :4], net(v[None])[:, :4])
                torch.testing.assert_close(net(u[None])[:, :4], net(u[:4][None]))
                (f,) = predict(net, [dict(id="unlabeled", f=u)], "cpu")
                self.assertEqual(len(f["transitions"]), 5)
                for row in f["transitions"]:
                    self.assertAlmostEqual(sum(row), 1.0, places=5)

    def test_target_changes_and_damage(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            write_jsonl(d / "targets.jsonl", [dict(id="sample", labels=[0, 1, 1])])
            (d / "complete.json").write_text("{}")
            sample = dict(
                id="sample", group="test-group", choices=2, pred=[{"choice": c} for c in (0, 1, 0)]
            )
            supervision(d, d, [sample])
            self.assertEqual(sample["y"].tolist(), [1, 1, 0])
            self.assertEqual(sample["update"].tolist(), [-1, 1, 0])
            # The earlier answer was right when produced, but is wrong under the new reference.
            self.assertEqual(sample["joint"].tolist(), [-1, 1, 2])
            f = dict(
                id="sample",
                chosen_prefix=1,
                p_correct=[1, 1, 0],
                p_update=[1, 0],
                transitions=[[0, 1, 0, 0], [0, 0, 1, 0]],
            )
            report = score([sample], [f])
            self.assertEqual((report["fixes"], report["regressions"]), (1, 0))
            self.assertEqual(
                (report["different_grade_pairs"], report["better_answer_chosen"]), (1, 1)
            )
            self.assertAlmostEqual(
                report["brier"], report["mean_bias_squared"] + report["centered_brier"]
            )

    def test_speaker_pair_ranking_is_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "complete.json").write_text("{}")
            write_jsonl(
                d / "targets.jsonl", [dict(id=f"p-{i}", labels=[None, i]) for i in range(2)]
            )
            rows = [
                dict(id=f"p-{i}", group="conv-49", choices=2, pred=[{"choice": 0}] * 2)
                for i in range(2)
            ]
            supervision(d, d, rows)
            self.assertEqual(rows[0]["joint"].tolist(), [-1, -1])
            f = [
                dict(id=r["id"], p_correct=[0.5, p]) for r, p in zip(rows, [0.9, 0.2], strict=True)
            ]
            result = score(rows, f)
            self.assertEqual(result["native_both_correct"], 0)
            self.assertEqual(result["support_ranking"]["wins"], 1)
            self.assertNotIn("selected_accuracy", result)

    def test_extra_fields_forbidden(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "inputs.jsonl"
            row, _ = next(generate())
            for key in ("gold", "category", "labels", "has_answer", "answer_session_ids"):
                write_jsonl(path, [dict(row, **{key: "leak"})])
                with self.assertRaisesRegex(ValueError, "Blind"):
                    inputs(path)
