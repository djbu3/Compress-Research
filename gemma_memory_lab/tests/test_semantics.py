import unittest

from gemma_memory_lab.semantics import (
    annotate_item, compute_ledger, normalize_bank, remove_profile_updates,
    source_catalog, validate_ledger,
)


class MemorySemanticsTests(unittest.TestCase):
    def item(self, text, identifier="s1", **metadata):
        return {"id": identifier, "memory": text,
                "metadata": {"session_date": "2026-12-14", **metadata}}

    def row(self, entity, text, source="s1", status="reported", **extra):
        return {"entity_id": entity, "event_id": entity + "_event",
                "claim": text, "source_ids": [source],
                "quotes": [{"source_id": source, "text": text}],
                "status": status, "include": True, "in_scope": True, **extra}

    def ledger(self, rows, **extra):
        return {"operation": "count", "count_by": "entity_id", "rows": rows,
                "expected_status": ["reported", "completed"],
                "completeness": "supported", "conflicts": [], **extra}

    def test_duplicate_occurrences_keep_sources_separate_and_are_stable(self):
        raw = [self.item("I own a piano.", "same", session="S1"),
               self.item("I own a piano.", "same", session="S2"),
               self.item("Other source", "same::occ:1")]
        bank = normalize_bank(raw)
        self.assertEqual(bank, normalize_bank(raw))
        self.assertEqual(len({item["id"] for item in bank}), 3)
        self.assertEqual(bank[0]["metadata"]["original_id"], "same")
        self.assertNotIn("evidence_dia_ids", bank[0]["metadata"])
        self.assertEqual(raw[0]["id"], "same")

    def test_update_ablation_preserves_two_coexisting_possessions(self):
        raw = [self.item("I own a piano.", "p", subtype="atomic_fact"),
               self.item("I own a guitar.", "g", subtype="atomic_fact"),
               self.item("Previously piano -> now guitar", "u", subtype="profile_update"),
               self.item("I sold a flute.", "f", subtype="atomic_fact", is_change=True)]
        bank = remove_profile_updates(raw)
        self.assertEqual([item["id"] for item in bank], ["p", "g", "f"])
        self.assertEqual(len(raw), 4)

    def test_month_and_year_keep_period_precision(self):
        item = self.item("I moved last month and changed jobs last year.")
        output = annotate_item(item)
        self.assertEqual(output["memory"], item["memory"])
        annotations = output["metadata"]["temporal_annotations"]
        self.assertEqual((annotations[0]["start"], annotations[0]["end"]),
                         ("2026-11-01", "2026-11-30"))
        self.assertEqual(annotations[0]["precision"], "month")
        self.assertEqual((annotations[1]["start"], annotations[1]["end"]),
                         ("2025-01-01", "2025-12-31"))

    def test_weekend_does_not_match_week_and_vagueness_is_not_guessed(self):
        output = annotate_item(self.item("Last weekend I visited; a few days ago I returned."))
        annotations = output["metadata"]["temporal_annotations"]
        self.assertEqual([a["expression"].lower() for a in annotations],
                         ["last weekend", "a few days ago"])
        self.assertTrue(all(a["ambiguous"] for a in annotations))
        self.assertTrue(all(a["start"] is None for a in annotations))

    def test_week_and_days_anchor_to_metadata_not_dates_in_prose(self):
        output = annotate_item(self.item("The old event was 2020-01-01. I called yesterday, this week."))
        first, second = output["metadata"]["temporal_annotations"]
        self.assertEqual(first["start"], "2026-12-13")
        self.assertEqual((second["start"], second["end"]), ("2026-12-14", "2026-12-20"))

    def test_invalid_or_untrusted_anchors_are_not_inferred(self):
        output = annotate_item(self.item("On 2026-12-14, yesterday was busy.", session_date="unknown"))
        self.assertNotIn("temporal_annotations", output["metadata"])
        output = annotate_item(self.item("Yesterday was busy.", session_date_verified=False))
        self.assertNotIn("temporal_annotations", output["metadata"])
        output = annotate_item(self.item("Previously yesterday -> now today", subtype="profile_update"))
        self.assertNotIn("temporal_annotations", output["metadata"])

    def test_no_source_id_or_quote_fallback(self):
        bank = [self.item("I own a piano.")]
        row = self.row("piano", "I own a piano.", source="missing")
        with self.assertRaisesRegex(ValueError, "unknown source"):
            validate_ledger(self.ledger([row]), bank)
        row = self.row("piano", "I own a guitar.")
        with self.assertRaisesRegex(ValueError, "not verbatim"):
            validate_ledger(self.ledger([row]), bank)
        row = self.row("piano", "I own a piano.")
        row["quotes"] = []
        with self.assertRaisesRegex(ValueError, "verbatim source quotes"):
            validate_ledger(self.ledger([row]), bank)

    def test_structural_validation_does_not_assert_entailment(self):
        bank = [self.item("I am considering selling my piano.")]
        row = self.row("piano", "I am considering selling my piano.")
        row["claim"] = "The piano has been sold."
        ledger = validate_ledger(self.ledger([row]), bank)
        self.assertFalse(ledger["structural_validation"]["semantic_entailment_verified"])
        self.assertEqual(compute_ledger(ledger)["support_level"], "structural_only")

    def test_count_deduplicates_identity_and_excludes_plans_by_explicit_status(self):
        bank = [self.item("I own a piano.", "p"), self.item("I own a guitar.", "g"),
                self.item("I might buy a violin.", "v")]
        rows = [self.row("piano", "I own a piano.", "p"),
                self.row("piano", "I own a piano.", "p"),
                self.row("guitar", "I own a guitar.", "g"),
                self.row("violin", "I might buy a violin.", "v", "planned")]
        result = compute_ledger(validate_ledger(self.ledger(rows), bank))
        self.assertTrue(result["supported"])
        self.assertEqual(result["value"], 2)

    def test_unknown_is_not_zero_and_conflicts_block_exact_count(self):
        ledger = validate_ledger(self.ledger([], completeness="unknown"), [])
        self.assertIsNone(compute_ledger(ledger)["value"])
        self.assertFalse(compute_ledger(ledger)["supported"])
        ledger = validate_ledger(self.ledger([], conflicts=[{"claim": "Unclear inventory"}]), [])
        self.assertFalse(compute_ledger(ledger)["supported"])
        ledger = validate_ledger(self.ledger([]), [])
        self.assertEqual(compute_ledger(ledger)["value"], 0)

    def test_sum_deduplicates_events_and_refuses_conflicting_amounts(self):
        bank = [self.item("Paid $10. Paid $12.")]
        a = self.row("guitar", "Paid $10.", value=10, unit="USD")
        ledger = self.ledger([a, dict(a)], operation="sum")
        self.assertEqual(compute_ledger(validate_ledger(ledger, bank))["value"], 10)
        b = self.row("guitar", "Paid $12.", value=12, unit="USD")
        ledger["rows"] = [a, b]
        result = compute_ledger(validate_ledger(ledger, bank))
        self.assertFalse(result["supported"])
        self.assertEqual(result["reason"], "conflicting_amounts_for_same_identity")

    def test_sum_rejects_mixed_units_and_nan(self):
        bank = [self.item("Paid 10 dollars and 12 euros.")]
        a = self.row("guitar", "10 dollars", value=10, unit="USD")
        b = self.row("piano", "12 euros", value=12, unit="EUR")
        result = compute_ledger(validate_ledger(self.ledger([a, b], operation="sum"), bank))
        self.assertFalse(result["supported"])
        a["value"] = float("nan")
        with self.assertRaisesRegex(ValueError, "finite"):
            validate_ledger(self.ledger([a], operation="sum"), bank)

    def test_catalog_uses_original_text_and_rejects_ambiguous_ids(self):
        bank = [self.item("Annotation display", memory_original="Original source")]
        self.assertEqual(source_catalog(bank)["s1"]["memory"], "Original source")
        with self.assertRaisesRegex(ValueError, "Duplicate occurrence"):
            source_catalog(bank + bank)


if __name__ == "__main__":
    unittest.main()
