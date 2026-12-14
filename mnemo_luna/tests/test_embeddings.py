"""Embedding alignment, validation, caching and request accounting contracts."""
from __future__ import annotations

import json
import os
import unittest
from unittest.mock import patch

import httpx

from mnemo_luna.config import EmbeddingConfig
from mnemo_luna.embeddings import CachedEmbedder
from mnemo_luna.store import Store
from mnemo_luna.transport import APIError, digest


def payload(vectors, *, indices=None, model="openai/text-embedding-3-small"):
    if indices is None:
        indices = list(range(len(vectors)))
    return {"model": model, "data": [{"index": i, "embedding": vector}
                                      for i, vector in zip(indices, vectors)]}


class EmbeddingTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(os.environ, {"OPENROUTER_API_KEY": "unit-test-key"}, clear=True)
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.store = Store(":memory:")
        self.addCleanup(self.store.close)
        self.cfg = EmbeddingConfig(dims=2, trust_env=False)

    def embedder_returning(self, data, *, cfg=None, status=200):
        requests = []

        def handle(request):
            requests.append(request)
            # Also exercise IEEE nonfinite payloads, which a server may emit despite JSON rules.
            return httpx.Response(status, content=json.dumps(data, allow_nan=True).encode())

        return CachedEmbedder(cfg or self.cfg, self.store,
                              transport=httpx.MockTransport(handle)), requests

    def test_out_of_order_rows_restore_input_order_and_duplicates(self):
        data = payload([[0.0, 2.0], [3.0, 0.0]], indices=[1, 0])
        embedder, requests = self.embedder_returning(data)
        vectors = embedder.embed(["alpha", "beta", "alpha"])
        self.assertEqual(vectors, [[3.0, 0.0], [0.0, 2.0], [3.0, 0.0]])
        self.assertEqual(len(requests), 1)
        body = json.loads(requests[0].content)
        self.assertEqual(body["input"], ["alpha", "beta"])
        self.assertEqual(body["encoding_format"], "float")
        self.assertEqual(embedder.embed(["beta", "alpha"]), [[0.0, 2.0], [3.0, 0.0]])
        self.assertEqual(len(requests), 1)
        self.assertEqual(embedder.receipts[0]["status"], "ok")

    def test_cache_is_bound_to_exact_text_and_encoder_identity(self):
        embedder, requests = self.embedder_returning(payload([[1.0, 2.0]]))
        embedder.embed(["same source"])
        embedder.embed(["same source"])
        self.assertEqual(len(requests), 1)
        embedder.embed(["same source "])
        self.assertEqual(len(requests), 2)
        for overrides in ({"revision": "new-revision"}, {"model": "different-encoder"},
                          {"base_url": "https://encoder.example/v1"}, {"dims": None}):
            with self.subTest(overrides=overrides):
                cfg = EmbeddingConfig(**{"dims": 2, "trust_env": False, **overrides})
                other, new_requests = self.embedder_returning(payload([[1.0, 2.0]]), cfg=cfg)
                other.embed(["same source"])
                self.assertEqual(len(new_requests), 1)

    def test_only_missing_unique_inputs_are_sent_in_each_batch(self):
        cfg = EmbeddingConfig(dims=2, batch_size=2, trust_env=False)
        requests = []

        def handle(request):
            requests.append(request)
            texts = json.loads(request.content)["input"]
            return httpx.Response(200, json=payload([[float(len(t)), 1.0] for t in texts]))

        embedder = CachedEmbedder(cfg, self.store, transport=httpx.MockTransport(handle))
        result = embedder.embed(["a", "bb", "ccc", "a", "dddd"])
        self.assertEqual(len(result), 5)
        self.assertEqual(len(requests), 2)
        self.assertEqual([json.loads(r.content)["input"] for r in requests], [["a", "bb"], ["ccc", "dddd"]])
        embedder.embed(["a", "eeeee"])
        self.assertEqual(json.loads(requests[-1].content)["input"], ["eeeee"])
        self.assertEqual(len(requests), 3)

    def test_bad_index_sets_fail_without_being_cached(self):
        cases = [
            payload([[1, 0], [0, 1]], indices=[0, 0]),
            payload([[1, 0], [0, 1]], indices=[0, 2]),
            payload([[1, 0], [0, 1]], indices=[False, 1]),
            payload([[1, 0], [0, 1]], indices=["0", 1]),
            {"data": [{"embedding": [1, 0]}, {"index": 1, "embedding": [0, 1]}]},
            {"data": ["invalid", {"index": 1, "embedding": [0, 1]}]},
            payload([[1, 0]]),
        ]
        for data in cases:
            with self.subTest(data=data):
                embedder, requests = self.embedder_returning(data)
                with self.assertRaises(APIError):
                    embedder.embed(["alpha", "beta"])
                self.assertEqual(len(requests), 1)
                self.assertEqual(embedder.receipts[0]["status"], "failed")
                key = digest({"encoder": self.cfg.identity(), "text": "alpha"})
                self.assertIsNone(self.store.cache_get("embeddings", key))

    def test_wrong_shapes_and_nonfinite_or_zero_vectors_fail(self):
        for vectors in ([[1, 2, 3]], [[0, 0]], [[float("nan"), 1]], [[float("inf"), 1]],
                        [[]], [["bad", 1]], [[1, 0], [0]]):
            with self.subTest(vectors=vectors):
                texts = [f"item{i}" for i in range(len(vectors))]
                embedder, requests = self.embedder_returning(payload(vectors))
                with self.assertRaises(APIError):
                    embedder.embed(texts)
                self.assertEqual(len(requests), 1)
                self.assertEqual(embedder.receipts[0]["status"], "failed")

    def test_http_and_payload_errors_are_redacted_with_no_retry(self):
        for status, data in ((429, {"error": "PRIVATE-ERROR-BODY"}),
                             (200, {"error": {"message": "PRIVATE-ERROR-BODY"}}),
                             (200, [])):
            with self.subTest(status=status, payload_type=type(data).__name__):
                embedder, requests = self.embedder_returning(data, status=status)
                with self.assertRaises(APIError) as failure:
                    embedder.embed(["alpha"])
                self.assertEqual(len(requests), 1)
                self.assertNotIn("PRIVATE-ERROR-BODY", str(failure.exception))
                self.assertNotIn("PRIVATE-ERROR-BODY", json.dumps(embedder.receipts))

    def test_bad_cache_entry_fails_locally_without_new_http_request(self):
        key = digest({"encoder": self.cfg.identity(), "text": "alpha"})
        self.store.cache_put("embeddings", key, ["not numeric", 0])
        embedder, requests = self.embedder_returning(payload([[1, 0]]))
        with self.assertRaises(APIError):
            embedder.embed(["alpha"])
        self.assertEqual(requests, [])

    def test_returned_encoder_allowlist_checked_before_cache_write(self):
        cfg = EmbeddingConfig(dims=2, expected_returned_models=["encoder/expected"])
        embedder, requests = self.embedder_returning(payload([[1, 0]], model="encoder/wrong"), cfg=cfg)
        with self.assertRaises(APIError):
            embedder.embed(["alpha"])
        self.assertEqual(len(requests), 1)
        key = digest({"encoder": cfg.identity(), "text": "alpha"})
        self.assertIsNone(self.store.cache_get("embeddings", key))

    def test_blank_inputs_are_not_replaced_with_fabricated_text(self):
        embedder, requests = self.embedder_returning(payload([[1, 0]]))
        self.assertEqual(embedder.embed([]), [])
        for texts in ([""], ["  "], ["alpha", None]):
            with self.subTest(texts=texts), self.assertRaises(ValueError):
                embedder.embed(texts)
        self.assertEqual(requests, [])


if __name__ == "__main__":
    unittest.main()
