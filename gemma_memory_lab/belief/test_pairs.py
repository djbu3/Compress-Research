import unittest

from belief.pairs import export, review_rows


class PairTests(unittest.TestCase):
    def setUp(self):
        c = dict(
            speaker_a="Jo",
            speaker_b="Lee",
            session_1_date_time="2024-01-01",
            session_1=[
                dict(speaker="Jo", dia_id=f"D1:{i}", text=f"Line {i}", query="HIDDEN")
                for i in range(4)
            ],
        )
        q = dict(question="What did Jo eat?", evidence=["D1:2"], answer="HIDDEN", category=4)
        swap = dict(
            category=5,
            question="What did Lee eat?",
            evidence=q["evidence"],
            adversarial_answer="HIDDEN",
        )
        qs = [
            q,
            q,
            swap,
            dict(swap, answer="No"),
            dict(swap, evidence=["D1:3"]),
            dict(q, question="Jo and Lee?"),
            dict(swap, question="Lee and Jo?"),
            dict(q, question="Joseph?"),
            dict(swap, question="Leeseph?"),
        ]
        self.rows = list(review_rows([dict(sample_id="conv-1", conversation=c, qa=qs)]))
        self.assertEqual(len(self.rows), 1)
        self.row = self.rows[0]

    def test_blind_inputs(self):
        self.assertNotIn("HIDDEN", str(self.rows))
        self.assertEqual(len(self.row["memories"]), 3)
        self.assertNotIn("Line 0", str(self.rows))
        reviewed = dict(self.row, verdict="approve", labels=["unsupported", "supported"])
        inputs, targets = export(self.rows, [reviewed])
        self.assertEqual(inputs[0]["memories"], inputs[1]["memories"])
        self.assertEqual([r["id"] for r in inputs], [r["id"] for r in targets])
        self.assertEqual(targets[0]["labels"], [None, None, None, 1])
        self.assertEqual(targets[1]["labels"][-1], 0)
        self.assertNotIn("labels", str(inputs))
        self.assertNotIn("evidence", str(inputs))

    def test_review_contract(self):
        self.assertEqual(export(self.rows, self.rows), ([], []))
        self.assertEqual(export(self.rows, [dict(self.row, verdict="exclude")]), ([], []))
        for review in (
            [],
            self.rows * 2,
            [dict(self.row, memories=[])],
            [dict(self.row, verdict="approve")],
            [dict(self.row, verdict="approve", labels=["supported"] * 2)],
        ):
            with self.assertRaises(ValueError):
                export(self.rows, review)
