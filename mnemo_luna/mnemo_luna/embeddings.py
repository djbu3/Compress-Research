"""Optional dense retrieval. Embedding requests are separate from generation calls."""
from __future__ import annotations

from typing import Any

import httpx
import numpy as np

from .config import EmbeddingConfig
from .store import Store
from .transport import APIError, digest, resolve_api_key


class CachedEmbedder:
    def __init__(self, cfg: EmbeddingConfig, store: Store,
                 *, transport: httpx.BaseTransport | None = None):
        self.cfg, self.store, self.transport = cfg, store, transport
        self.receipts: list[dict[str, Any]] = []

    def _validate(self, vectors, count):
        try:
            matrix = np.asarray(vectors, dtype=np.float64)
            valid = (matrix.ndim == 2 and matrix.shape[0] == count and matrix.shape[1] > 0
                     and np.isfinite(matrix).all() and (np.linalg.norm(matrix, axis=1) > 0).all())
            if self.cfg.dims is not None:
                valid = valid and matrix.shape[1] == self.cfg.dims
        except (ValueError, TypeError, IndexError):
            valid = False
        if not valid:
            raise APIError("Invalid embedding dimensions, count, finite values, or zero vector")
        return matrix.tolist()

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        if any(not isinstance(t, str) or not t.strip() for t in texts):
            raise ValueError("Embeddings require nonempty text; no placeholder substitution")
        unique = list(dict.fromkeys(texts))
        keys = {t: digest({"encoder": self.cfg.identity(), "text": t}) for t in unique}
        vectors = {t: self.store.cache_get("embeddings", keys[t]) for t in unique}
        missing = [t for t in unique if vectors[t] is None]
        for offset in range(0, len(missing), self.cfg.batch_size):
            batch = missing[offset: offset + self.cfg.batch_size]
            body = {"model": self.cfg.model, "input": batch, "encoding_format": "float"}
            receipt: dict[str, Any] = {"stage": "embed", "requested_model": self.cfg.model,
                                      "revision": self.cfg.revision, "items": len(batch),
                                      "request_sha256": digest(body), "http_requests": 0,
                                      "status": "not_sent"}
            self.receipts.append(receipt)
            try:
                key = resolve_api_key(self.cfg)
                with httpx.Client(timeout=self.cfg.timeout, trust_env=self.cfg.trust_env,
                                  transport=self.transport, follow_redirects=False) as client:
                    receipt["http_requests"] = 1
                    r = client.post(self.cfg.base_url.rstrip("/") + "/embeddings",
                                    headers={"Authorization": f"Bearer {key}"}, json=body)
                receipt["http_status"] = r.status_code
                if not 200 <= r.status_code < 300:
                    raise APIError(f"Embedding HTTP {r.status_code}; no retry performed")
                data = r.json()
                if not isinstance(data, dict) or data.get("error"):
                    raise APIError("Embedding API returned an error payload")
                receipt["returned_model"] = data.get("model")
                receipt["provider"] = data.get("provider")
                receipt["identity_status"] = ("requested_alias_reported" if data.get("model") == self.cfg.model
                                               else "provider_resolved_or_unreported")
                if self.cfg.expected_returned_models and data.get("model") not in self.cfg.expected_returned_models:
                    raise APIError("Embedding model did not match the configured allowlist")
                rows = data.get("data")
                if not isinstance(rows, list) or len(rows) != len(batch):
                    raise APIError("Embedding API returned the wrong number of vectors")
                indices = [row.get("index") for row in rows if isinstance(row, dict)]
                if any(type(i) is not int for i in indices) or sorted(indices) != list(range(len(batch))):
                    raise APIError("Embedding API returned missing or duplicate vector indices")
                ordered = sorted(rows, key=lambda row: row["index"])
                result = self._validate([row["embedding"] for row in ordered], len(batch))
                for t, vector in zip(batch, result):
                    vectors[t] = vector
                    self.store.cache_put("embeddings", keys[t], vector)
                receipt["dimensions"] = len(result[0])
                receipt["status"] = "ok"
            except APIError:
                receipt["status"] = "failed"
                raise
            except (ValueError, KeyError, TypeError, httpx.HTTPError):
                receipt["status"] = "failed"
                raise APIError("Embedding network or payload failure; no retry performed") from None
        return self._validate([vectors[t] for t in texts], len(texts))
