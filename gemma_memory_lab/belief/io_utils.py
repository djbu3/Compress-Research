"""Private, atomic experiment files. Generation never reads reference rows."""

import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()
    ).hexdigest()


def atomic(path, emit):
    path = Path(path)
    path.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            emit(f)
            f.flush()
            os.fsync(f.fileno())
            f.close()
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)


def write_jsonl(path, rows):
    def emit(f):
        for row in rows:
            f.write((json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n").encode())

    atomic(path, emit)


def write_json(path, obj):
    atomic(
        path,
        lambda f: f.write(
            (json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        ),
    )


def bind(path, identity):
    path = Path(path)
    if not path.exists():
        write_json(path, identity)
    elif json.loads(path.read_text(encoding="utf-8")) != identity:
        raise ValueError("Experiment inputs or protocol changed. Use a fresh directory.")


def records(path):
    data = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]
    if not data or any(not isinstance(r.get("id"), str) or not r["id"].strip() for r in data):
        raise ValueError("Expected nonempty JSONL with string IDs")
    if len({r["id"] for r in data}) != len(data):
        raise ValueError("Duplicate ID")
    return data


def inputs(path):
    rows = records(path)
    for r in rows:
        if set(r) != {"id", "group", "question", "initial", "memories", "choices"}:
            raise ValueError(
                "Blind inputs require exactly id, group, question, initial, memories, choices"
            )
        if not (
            isinstance(r["initial"], str)
            and isinstance(r["memories"], list)
            and r["memories"]
            and isinstance(r["choices"], list)
            and len(r["choices"]) in (0, 2, 3, 4)
            and all(
                isinstance(t, str) and t.strip()
                for t in [r["group"], r["question"], *r["memories"], *r["choices"]]
            )
            and len(set(r["choices"])) == len(r["choices"])
        ):
            raise ValueError("Invalid blind input")
    if len({bool(r["choices"]) for r in rows}) != 1:
        raise ValueError("Separate choice and free-response panels")
    return rows
