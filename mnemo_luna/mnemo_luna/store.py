"""Transactional source storage; raw sessions survive extraction failures."""
from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path
from typing import Any


class StoreError(RuntimeError):
    pass


def _dump(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False)


class Store:
    def __init__(self, path: str):
        if path != ":memory:":
            Path(path).expanduser().parent.mkdir(parents=True, exist_ok=True)
            path = str(Path(path).expanduser())
        self.db = sqlite3.connect(path, timeout=30, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS sessions(
          user_id TEXT NOT NULL, session_id TEXT NOT NULL,
          input_hash TEXT NOT NULL, extraction_hash TEXT NOT NULL,
          status TEXT NOT NULL, payload TEXT NOT NULL, error TEXT,
          PRIMARY KEY(user_id, session_id));
        CREATE TABLE IF NOT EXISTS cache(
          namespace TEXT NOT NULL, key TEXT NOT NULL, payload TEXT NOT NULL,
          PRIMARY KEY(namespace,key));
        CREATE TABLE IF NOT EXISTS receipts(
          id INTEGER PRIMARY KEY, user_id TEXT NOT NULL, payload TEXT NOT NULL);
        """)
        self.db.commit()

    def close(self):
        self.db.close()

    def reserve(self, user_id: str, session: dict, input_hash: str, extraction_hash: str,
                *, retry_failed: bool = False, raw_only: bool = False) -> dict | None:
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                row = self.db.execute("SELECT * FROM sessions WHERE user_id=? AND session_id=?",
                                      (user_id, session["session_id"])).fetchone()
                if row:
                    if row["input_hash"] != input_hash:
                        raise StoreError("Session ID already exists with different source content or date")
                    if row["status"] == "ready":
                        if row["extraction_hash"] != extraction_hash and not raw_only:
                            raise StoreError("Extraction configuration changed; use a separate store for comparison")
                        self.db.commit()
                        return json.loads(row["payload"])
                    if row["status"] == "raw" and raw_only:
                        self.db.commit()
                        return json.loads(row["payload"])
                    if row["status"] == "pending":
                        raise StoreError("Session extraction is pending; no duplicate request was started")
                    if row["status"] == "failed" and not retry_failed:
                        raise StoreError("Previous extraction failed; raw source retained. Use retry_failed=True explicitly")
                    self.db.execute("UPDATE sessions SET extraction_hash=?,status=?,payload=?,error=NULL "
                                    "WHERE user_id=? AND session_id=?",
                                    (extraction_hash, "raw" if raw_only else "pending", _dump(session),
                                     user_id, session["session_id"]))
                else:
                    self.db.execute("INSERT INTO sessions VALUES (?,?,?,?,?,?,NULL)",
                                    (user_id, session["session_id"], input_hash, extraction_hash,
                                     "raw" if raw_only else "pending", _dump(session)))
                self.db.commit()
                return None
            except Exception:
                self.db.rollback()
                raise

    def finish(self, user_id: str, session: dict):
        with self.lock, self.db:
            self.db.execute("UPDATE sessions SET status='ready',payload=?,error=NULL "
                            "WHERE user_id=? AND session_id=?",
                            (_dump(session), user_id, session["session_id"]))

    def fail(self, user_id: str, session_id: str, error_type: str, *, session=None):
        with self.lock, self.db:
            self.db.execute("UPDATE sessions SET status='failed',error=?,payload=COALESCE(?,payload) "
                            "WHERE user_id=? AND session_id=?",
                            (error_type, _dump(session) if session is not None else None, user_id, session_id))

    def recover_pending(self, user_id: str, session_id: str) -> None:
        """Explicit crash recovery, after the caller has stopped the old worker. No API call."""
        with self.lock, self.db:
            changed = self.db.execute("UPDATE sessions SET status='failed',error='manual_crash_recovery' "
                                      "WHERE user_id=? AND session_id=? AND status='pending'",
                                      (user_id, session_id)).rowcount
            if not changed:
                raise StoreError("No pending session with that user/session ID")

    def sessions(self, user_id: str) -> list[dict]:
        with self.lock:
            rows = self.db.execute("SELECT * FROM sessions WHERE user_id=? ORDER BY rowid", (user_id,)).fetchall()
        result = []
        for row in rows:
            session = json.loads(row["payload"])
            session["extraction_status"] = row["status"]
            if row["status"] != "ready":
                session.setdefault("warnings", []).append(
                    f"Session {row['session_id']}: extraction {row['status']}; only original sources are available")
            result.append(session)
        return result

    def cache_get(self, namespace: str, key: str) -> Any | None:
        with self.lock:
            row = self.db.execute("SELECT payload FROM cache WHERE namespace=? AND key=?", (namespace, key)).fetchone()
        return json.loads(row[0]) if row else None

    def cache_put(self, namespace: str, key: str, value: Any):
        with self.lock, self.db:
            self.db.execute("INSERT OR REPLACE INTO cache VALUES (?,?,?)", (namespace, key, _dump(value)))

    def record_receipts(self, user_id: str, receipts: list[dict]):
        with self.lock, self.db:
            self.db.executemany("INSERT INTO receipts(user_id,payload) VALUES (?,?)",
                                [(user_id, _dump(r)) for r in receipts])

    def receipts(self, user_id: str) -> list[dict]:
        with self.lock:
            return [json.loads(r[0]) for r in self.db.execute(
                "SELECT payload FROM receipts WHERE user_id=? ORDER BY id", (user_id,))]
