"""Deterministic ranking and content-bound embedding caches.

New implementation for the research kit. Dense retrieval, Unicode BM25, and RRF
are separate, explicit modes. Cached vectors are attached to the exact ordered
bank inputs and encoder identity, never merely a conversation or bank filename.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

from .transport import ConfigurationError, InvalidResponseError

LEXICAL_MODES = {"bm25", "speaker", "dialogue"}


class CacheIntegrityError(RuntimeError):
    """A cache failed its input, encoder, shape, or checksum validation."""


def _json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def _hash(value: Any) -> str:
    return hashlib.sha256(_json(value).encode("utf-8")).hexdigest()


def _tokens(text: str) -> list[str]:
    # Unicode letters and numbers, including Korean, rather than ASCII-only words.
    return re.findall(r"[^\W_]+", text.casefold(), flags=re.UNICODE)


def _matrix_hash(matrix: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(matrix, dtype="<f4").tobytes()).hexdigest()


def _validate_matrix(matrix: Any, rows: int, dims: int | None = None) -> np.ndarray:
    try:
        result = np.asarray(matrix, dtype=np.float32)
    except (ValueError, TypeError):
        raise InvalidResponseError("Encoder did not return a numerical matrix") from None
    if (result.ndim != 2 or result.shape[0] != rows or result.shape[1] == 0
            or not np.isfinite(result).all()):
        raise InvalidResponseError("Encoder matrix has invalid rows, dimensions, or non-finite values")
    if dims is not None and result.shape[1] != dims:
        raise InvalidResponseError("Query and bank embedding dimensions differ")
    if np.any(np.linalg.norm(result.astype(np.float64), axis=1) == 0):
        raise InvalidResponseError("Zero embedding vectors cannot define cosine similarity")
    return result


def _normalise(matrix: np.ndarray) -> np.ndarray:
    result = matrix.astype(np.float64)
    return (result / np.linalg.norm(result, axis=1, keepdims=True)).astype(np.float32)


def _order(scores: np.ndarray) -> np.ndarray:
    # Explicit input-order tie break makes both lexical and dense ranking stable.
    return np.lexsort((np.arange(len(scores)), -scores))


class Retriever:
    def __init__(self, bank: list[dict[str, Any]], embedder: Any = None,
                 cache_dir: str | Path | None = None, mode: str = "dense"):
        if mode not in LEXICAL_MODES | {"dense", "rrf"}:
            raise ConfigurationError("Unknown retrieval mode")
        if not isinstance(bank, list):
            raise ConfigurationError("A memory bank must be a list")
        for item in bank:
            if (not isinstance(item, dict) or not isinstance(item.get("id"), str)
                    or not item["id"] or not isinstance(item.get("memory"), str)
                    or not isinstance(item.get("metadata", {}), dict)):
                raise ConfigurationError("Every bank item needs a string id, memory text, and object metadata")
        # Freeze caller inputs. A later annotation or reordering by the caller
        # must not attach this retriever's vectors to a different live bank.
        self.bank = json.loads(_json(bank))
        bank = self.bank
        self.mode = mode
        self.embedder = embedder
        self.cache_dir = Path(cache_dir) if cache_dir is not None else None
        self.texts = [item["memory"] for item in bank]
        inputs = [{"id": item["id"], "memory": item["memory"]} for item in bank]
        self._inputs_digest = _hash(inputs)
        self._bank_digest = _hash(bank)
        self._matrix: np.ndarray | None = None
        self._vector_digest: str | None = None
        self._encoder_fingerprint: str | None = None
        self._cache_key: str | None = None
        if mode not in LEXICAL_MODES:
            if embedder is None or not callable(getattr(embedder, "embed", None)):
                raise ConfigurationError("Dense and RRF retrieval require an embedder")
            fingerprint = getattr(embedder, "fingerprint", None)
            if callable(fingerprint):
                fingerprint = fingerprint()
            if not isinstance(fingerprint, str) or not fingerprint:
                identity = getattr(embedder, "identity", None)
                if callable(identity):
                    fingerprint = _hash(identity())
                elif self.cache_dir is not None:
                    raise ConfigurationError("Disk caching requires an explicit encoder fingerprint or identity")
                else:
                    fingerprint = "unverified-in-memory:" + type(embedder).__module__ + "." + type(embedder).__qualname__
            self._encoder_fingerprint = fingerprint
            self._cache_key = _hash(self._cache_identity())
        self._doc_terms = [Counter(_tokens(text)) for text in self.texts]
        if mode in {"speaker", "dialogue"}:
            for terms, item in zip(self._doc_terms, bank):
                md = item.get("metadata", {})
                owner = md.get("source_owner") or md.get("speaker")
                if owner and owner not in {"user", "assistant", "unspecified", "derived_summary"}:
                    terms.update(_tokens(owner))
        if mode == "dialogue":
            from .links import expand_links
            if bank and not any("dialogue_links" in it["metadata"] for it in bank):
                raise ConfigurationError("Dialogue ranking requires a --link bank")
            # Validate all links once before scoring. Never follow a second hop.
            expand_links(bank, range(len(bank)))
            by_id = {item["id"]: i for i, item in enumerate(bank)}
            self._neighbors = [[by_id[x] for x in it["metadata"].get("dialogue_links", ())]
                               for it in bank]
        self._lengths = np.asarray([sum(terms.values()) for terms in self._doc_terms], dtype=np.float64)
        self._average_length = float(self._lengths.mean()) if len(bank) else 0.0
        document_frequencies: Counter[str] = Counter()
        for terms in self._doc_terms:
            document_frequencies.update(terms.keys())
        self._idf = {term: math.log1p((len(bank) - count + 0.5) / (count + 0.5))
                     for term, count in document_frequencies.items()}

    def _cache_identity(self) -> dict[str, Any]:
        return {"format": "gemma-memory-embedding-cache-v1",
                "ordered_inputs_sha256": self._inputs_digest,
                "encoder_fingerprint": self._encoder_fingerprint,
                "preprocessing": "identity-text-v1", "rows": len(self.bank)}

    def identity(self) -> dict[str, Any]:
        return {"mode": self.mode, "bank_sha256": self._bank_digest,
                "ordered_inputs_sha256": self._inputs_digest,
                "encoder_fingerprint": self._encoder_fingerprint,
                "cache_key": self._cache_key, "matrix_sha256": self._vector_digest,
                "rows": len(self.bank), "tie_break": "bank_row_ascending",
                "bm25": {"k1": 1.5, "b": 0.75, "tokenizer": "unicode-casefold-v1"},
                "rrf": {"k": 60, "sparse_zero_scores": "excluded"}}

    def _cache_path(self) -> Path | None:
        if self.cache_dir is None or self._cache_key is None:
            return None
        return self.cache_dir / ("embeddings_" + self._cache_key + ".npz")

    def _read_cache(self, path: Path) -> np.ndarray:
        try:
            with np.load(path, allow_pickle=False) as archive:
                if set(archive.files) != {"vectors", "manifest"}:
                    raise CacheIntegrityError("Embedding cache has unexpected fields")
                metadata = json.loads(str(archive["manifest"].item()))
                matrix = archive["vectors"].copy()
            if not isinstance(metadata, dict):
                raise CacheIntegrityError("Embedding cache manifest is invalid")
            for name, expected in self._cache_identity().items():
                if metadata.get(name) != expected:
                    raise CacheIntegrityError("Embedding cache input or encoder identity mismatch")
            matrix = _validate_matrix(matrix, len(self.bank))
            if (metadata.get("dimensions") != matrix.shape[1]
                    or metadata.get("matrix_sha256") != _matrix_hash(matrix)):
                raise CacheIntegrityError("Embedding cache dimensions or checksum mismatch")
            return matrix
        except CacheIntegrityError:
            raise
        except Exception:
            # Do not silently hide corruption by presenting a recomputation as a
            # cache hit. The caller can explicitly remove the corrupt file.
            raise CacheIntegrityError("Embedding cache failed integrity validation") from None

    def _write_cache(self, path: Path, matrix: np.ndarray) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        metadata = {**self._cache_identity(), "dimensions": matrix.shape[1],
                    "matrix_sha256": _matrix_hash(matrix)}
        temporary: str | None = None
        try:
            with tempfile.NamedTemporaryFile(mode="wb", dir=path.parent,
                                             prefix=".embeddings-", suffix=".tmp.npz",
                                             delete=False) as output:
                temporary = output.name
                np.savez(output, vectors=matrix.astype(np.float32),
                         manifest=np.asarray(_json(metadata)))
                output.flush()
                os.fsync(output.fileno())
            # One archive holds the vectors and their manifest, so concurrent
            # writers cannot expose a manifest/vector pair from different writes.
            os.replace(temporary, path)
            temporary = None
        finally:
            if temporary is not None:
                try:
                    os.unlink(temporary)
                except FileNotFoundError:
                    pass

    def _ensure_matrix(self) -> np.ndarray:
        if self._matrix is not None:
            return self._matrix
        path = self._cache_path()
        if path is not None and path.exists():
            matrix = self._read_cache(path)
        else:
            matrix = _validate_matrix(self.embedder.embed(self.texts), len(self.bank))
            if path is not None:
                self._write_cache(path, matrix)
        self._vector_digest = _matrix_hash(matrix)
        self._matrix = _normalise(matrix)
        return self._matrix

    def _bm25_scores(self, query: str) -> np.ndarray:
        scores = np.zeros(len(self.bank), dtype=np.float64)
        if not self._average_length:
            return scores
        query_terms = Counter(_tokens(query))
        for index, terms in enumerate(self._doc_terms):
            norm = 1.5 * (1 - 0.75 + 0.75 * self._lengths[index] / self._average_length)
            for term, count in query_terms.items():
                frequency = terms.get(term, 0)
                if frequency:
                    scores[index] += (count * self._idf[term] * frequency * 2.5
                                      / (frequency + norm))
        return scores

    def search(self, query: str, k: int) -> list[int]:
        if not isinstance(query, str) or not query.strip():
            raise ConfigurationError("Retrieval query must be nonempty text")
        if isinstance(k, bool) or not isinstance(k, int) or k < 0:
            raise ConfigurationError("Retrieval k must be a nonnegative integer")
        if not self.bank or k == 0:
            return []
        k = min(k, len(self.bank))
        if self.mode in LEXICAL_MODES:
            sparse_scores = self._bm25_scores(query)
            if self.mode == "dialogue":
                # A reply can be relevant even when only the question before
                # it names the event. Favor own text over contextual matches.
                adjacent = np.asarray([max((sparse_scores[j] for j in refs), default=0.0)
                                       for refs in self._neighbors])
                sparse_scores = sparse_scores + 0.5 * adjacent
            return [int(i) for i in _order(sparse_scores) if sparse_scores[i] > 0][:k]
        matrix = self._ensure_matrix()
        query_vector = _validate_matrix(self.embedder.embed([query]), 1, matrix.shape[1])
        dense_scores = matrix @ _normalise(query_vector)[0]
        dense_order = _order(dense_scores)
        if self.mode == "dense":
            return [int(i) for i in dense_order[:k]]
        sparse_scores = self._bm25_scores(query)
        sparse_order = [int(i) for i in _order(sparse_scores) if sparse_scores[i] > 0]
        fused_scores = np.zeros(len(self.bank), dtype=np.float64)
        for rank, index in enumerate(dense_order, 1):
            fused_scores[index] += 1.0 / (60 + rank)
        for rank, index in enumerate(sparse_order, 1):
            fused_scores[index] += 1.0 / (60 + rank)
        return [int(i) for i in _order(fused_scores)[:k]]
