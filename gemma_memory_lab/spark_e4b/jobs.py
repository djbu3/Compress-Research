"""Create immutable, role-separated inference jobs on a private host."""
import hashlib
import json
from pathlib import Path


def get(path):
    return json.loads(Path(path).read_text())


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def submit(role, tag, inputs, seed=17):
    if role not in ("g", "r", "j") or not tag.replace("_", "").isalnum():
        raise ValueError("Invalid job name")
    root = Path(role)
    root.mkdir(exist_ok=True)
    path = root / (tag + ".job")
    data = json.dumps({"seed": seed, "inputs": inputs}, ensure_ascii=False)
    if path.exists():
        if path.read_text() != data:
            raise ValueError("Cannot change a frozen job")
    else:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(data)
        tmp.replace(path)
    print(role, tag, len(inputs), sha(data))


def result(role, tag):
    base = Path(role) / tag
    raw = base.with_suffix(".job").read_text()
    inputs = json.loads(raw)["inputs"]
    output = get(base.with_suffix(".result"))
    if output["job_sha"] != sha(raw) or output["identity"]["role"] != role:
        raise ValueError("Worker/job mismatch")
    for messages, row in zip(inputs, output["rows"], strict=True):
        if row["input_sha"] != sha(json.dumps(messages)):
            raise ValueError("Input order changed")
    return output["rows"]
