"""Raw antecedents for the writer. Retrieval has no dependence on prior completions."""
from __future__ import annotations

import numpy as np

from .retrieval import BM25, tokenize
from .temporal import validate_report_date


class HistoryIndex:
    """One ordered history belonging to one user. Index only original dialogue.

    Each dense document is embedded independently. Vocabulary statistics, ranking
    and selection use only eligible rows. The current query contains no benchmark QA.
    """
    def __init__(self, sessions, embedder=None):
        self.rows = []
        self.positions = {}
        self.slices = {}
        self.dates = {}
        self.docs = []
        for index, session in enumerate(sessions):
            key = session["session_id"]
            if key in self.positions:
                raise ValueError("Duplicate history session")
            self.positions[key] = index
            when = validate_report_date(session.get("reported_at"))
            self.dates[key] = when
            start = len(self.rows)
            for turn in session["turns"]:
                if not turn["content"].strip():
                    continue
                self.rows.append({**turn, "session_id": key, "reported_at": when})
                self.docs.append(turn["content"])
            self.slices[key] = slice(start, len(self.rows))
        self.vectors = None
        if embedder is not None and self.docs:
            vectors = np.asarray(embedder.embed(self.docs), dtype=float)
            if (vectors.ndim != 2 or len(vectors) != len(self.docs) or not np.isfinite(vectors).all()
                    or np.any(np.linalg.norm(vectors, axis=1) == 0)):
                raise ValueError("Invalid history embeddings")
            self.vectors = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

    def select(self, sid, mode="retrieve", k=5):
        if mode not in {"off", "previous", "retrieve"} or type(k) is not int or k < 1:
            raise ValueError("Invalid history selection")
        span, date = self.slices[sid], self.dates[sid]
        if mode == "off" or not span.start or span.start == span.stop:
            return []
        eligible = [i for i in range(span.start)
                    if not date or (self.rows[i]["reported_at"] and self.rows[i]["reported_at"] <= date)]
        if not eligible:
            return []
        if mode == "previous":
            last = self.rows[eligible[-1]]["session_id"]
            return self.rows[self.slices[last]]
        query = " ".join(self.docs[span])
        sparse = BM25([tokenize_doc(self.docs[i]) for i in eligible]).score(tokenize_doc(query))
        scores = [sparse]
        if self.vectors is not None:
            # Mean of current turn vectors avoids silent truncation of a long session.
            vector = np.mean(self.vectors[span], axis=0)
            scores.append(self.vectors[eligible] @ vector)
        fused = {}
        for values in scores:
            order = sorted((i for i in range(len(eligible)) if values[i] > 0),
                           key=lambda i: (-values[i], -i))
            for rank, i in enumerate(order, 1):
                idx = eligible[i]
                fused[idx] = fused.get(idx, 0) + 1 / (60 + rank)
        chosen = sorted(fused, key=lambda i: (-fused[i], -i))[:k]
        return [self.rows[i] for i in sorted(chosen)]


def tokenize_doc(text):
    # Keep multilingual tokens and negations. Limit lexical influence of repetition in a session.
    return " ".join(dict.fromkeys(tokenize(text)))
