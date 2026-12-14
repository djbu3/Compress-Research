"""Offline checks for bank/encoder cache identity and retrieval behavior."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from gemma_memory_lab.retrieval import CacheIntegrityError, Retriever
from gemma_memory_lab.transport import InvalidResponseError


def bank(*texts):
    return [{"id": f"m{i}", "memory": text, "metadata": {"session": "s1"}}
            for i, text in enumerate(texts)]


class ToyEncoder:
    def __init__(self, revision="r1"):
        self.revision = revision
        self.calls = []

    def fingerprint(self):
        return "toy-encoder-" + self.revision

    def embed(self, texts):
        self.calls.append(list(texts))
        vectors = []
        for text in texts:
            if "piano" in text:
                vectors.append([1, 0, 0])
            elif "guitar" in text:
                vectors.append([0, 1, 0])
            else:
                vectors.append([0, 0, 1])
        return np.asarray(vectors, dtype=np.float32)


class RetrievalTests(unittest.TestCase):
    def test_dense_ranks_and_ties_are_stable(self):
        retriever = Retriever(bank("piano", "guitar", "a piano"), ToyEncoder())
        self.assertEqual(retriever.search("piano", 3), [0, 2, 1])
        self.assertEqual(retriever.search("piano", 3), [0, 2, 1])

    def test_cache_reuses_only_exact_ordered_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            original = bank("piano", "guitar")
            encoder = ToyEncoder()
            first = Retriever(original, encoder, directory)
            self.assertEqual(first.search("piano", 1), [0])
            self.assertEqual(len(encoder.calls), 2)
            reuse_encoder = ToyEncoder()
            reuse = Retriever(original, reuse_encoder, directory)
            self.assertEqual(reuse.search("piano", 1), [0])
            self.assertEqual(reuse_encoder.calls, [["piano"]])
            reordered_encoder = ToyEncoder()
            reordered = Retriever(original[::-1], reordered_encoder, directory)
            self.assertEqual(reordered.search("piano", 1), [1])
            self.assertEqual(len(reordered_encoder.calls), 2)
            self.assertNotEqual(first.identity()["cache_key"], reordered.identity()["cache_key"])

    def test_annotation_change_and_encoder_change_invalidate_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            original = bank("piano", "guitar")
            first = Retriever(original, ToyEncoder(), directory)
            first.search("piano", 1)
            changed = bank("piano [event date November 2026]", "guitar")
            new_encoder = ToyEncoder()
            annotated = Retriever(changed, new_encoder, directory)
            annotated.search("piano", 1)
            self.assertEqual(len(new_encoder.calls), 2)
            self.assertNotEqual(first.identity()["cache_key"], annotated.identity()["cache_key"])
            model_encoder = ToyEncoder("r2")
            model_changed = Retriever(original, model_encoder, directory)
            model_changed.search("piano", 1)
            self.assertEqual(len(model_encoder.calls), 2)
            self.assertNotEqual(first.identity()["cache_key"], model_changed.identity()["cache_key"])

    def test_checksum_detects_silently_reordered_vectors(self):
        with tempfile.TemporaryDirectory() as directory:
            memories = bank("piano", "guitar")
            Retriever(memories, ToyEncoder(), directory).search("piano", 1)
            path = next(Path(directory).glob("*.npz"))
            with np.load(path, allow_pickle=False) as saved:
                vectors = saved["vectors"].copy()[::-1]
                manifest = saved["manifest"].copy()
            np.savez(path, vectors=vectors, manifest=manifest)
            with self.assertRaises(CacheIntegrityError):
                Retriever(memories, ToyEncoder(), directory).search("piano", 1)

    def test_manifest_detects_wrong_input_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            memories = bank("piano", "guitar")
            Retriever(memories, ToyEncoder(), directory).search("piano", 1)
            path = next(Path(directory).glob("*.npz"))
            with np.load(path, allow_pickle=False) as saved:
                vectors = saved["vectors"].copy()
                manifest = json.loads(str(saved["manifest"].item()))
            manifest["ordered_inputs_sha256"] = "wrong-bank"
            np.savez(path, vectors=vectors, manifest=np.asarray(json.dumps(manifest)))
            with self.assertRaises(CacheIntegrityError):
                Retriever(memories, ToyEncoder(), directory).search("piano", 1)

    def test_unicode_bm25_and_zero_matches(self):
        retriever = Retriever(bank("서울 메모리 연구", "부산 바다 여행"), mode="bm25")
        self.assertEqual(retriever.search("서울", 2), [0])
        self.assertEqual(retriever.search("unknownword", 2), [])

    def test_rrf_uses_sparse_evidence_as_well_as_dense(self):
        memories = bank("piano keyword", "guitar", "other")
        dense = Retriever(memories, ToyEncoder(), mode="dense")
        fused = Retriever(memories, ToyEncoder(), mode="rrf")
        self.assertEqual(dense.search("guitar keyword", 1), [1])
        self.assertEqual(fused.search("guitar keyword", 2), [1, 0])
        # Dense ties select row 0; a sparse hit on row 2 must move it above row 1.
        self.assertEqual(fused.search("piano other", 3), [0, 2, 1])

    def test_caller_mutation_does_not_change_frozen_bank(self):
        memories = bank("piano", "guitar")
        retriever = Retriever(memories, ToyEncoder())
        before = retriever.identity()
        memories[0]["memory"] = "guitar"
        self.assertEqual(retriever.search("piano", 1), [0])
        self.assertEqual(retriever.bank[0]["memory"], "piano")
        self.assertEqual(before["bank_sha256"], retriever.identity()["bank_sha256"])

    def test_empty_bank_and_zero_k_make_no_encoder_calls(self):
        encoder = ToyEncoder()
        self.assertEqual(Retriever([], encoder).search("query", 5), [])
        self.assertEqual(Retriever(bank("piano"), encoder).search("query", 0), [])
        self.assertEqual(encoder.calls, [])

    def test_query_dimensions_cannot_silently_mismatch(self):
        class BadEncoder(ToyEncoder):
            def embed(self, texts):
                return np.ones((len(texts), 3 if len(texts) > 1 else 2))
        with self.assertRaises(InvalidResponseError):
            Retriever(bank("piano", "guitar"), BadEncoder()).search("piano", 1)

    def test_zero_vector_is_rejected(self):
        class BadEncoder(ToyEncoder):
            def embed(self, texts):
                return np.zeros((len(texts), 3))
        with self.assertRaises(InvalidResponseError):
            Retriever(bank("piano"), BadEncoder()).search("piano", 1)


if __name__ == "__main__":
    unittest.main()
