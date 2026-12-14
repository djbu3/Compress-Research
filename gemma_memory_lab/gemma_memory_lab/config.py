"""Explicit model identities and experimental controls. Secrets stay in env vars."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def load_config(path):
    config = json.loads(Path(path).read_text())
    if config.get("objective") != "verified_answer_correctness":
        raise ValueError("objective must be verified_answer_correctness")
    if not isinstance(config.get("models"), dict) or not config["models"]:
        raise ValueError("models registry is required")
    for name, model in config["models"].items():
        if model.get("kind") == "gemma4b" and not model.get("checkpoint"):
            raise ValueError(f"Gemma checkpoint provenance is required for {name}")
    return config


def endpoint_config(config, name):
    from .transport import Endpoint
    raw = dict(config["models"][name])
    for key in ("kind", "checkpoint", "description"):
        raw.pop(key, None)
    return Endpoint.from_dict(raw)


def model_identity(config, name):
    item = config["models"][name]
    return {"registry_name": name, "kind": item.get("kind"),
            "checkpoint": item.get("checkpoint"),
            "endpoint": endpoint_config(config, name).identity()}


def require_independent_judge(config, core, reader, judge):
    judge_ep = endpoint_config(config, judge)
    judge_model = judge_ep.model_name.lower().removeprefix("openai/")
    for role in (core, reader):
        other = endpoint_config(config, role)
        other_model = other.model_name.lower().removeprefix("openai/")
        if judge_model == other_model:
            raise ValueError("Judge must differ from the reader and Gemma core model; "
                             "use a separate pinned judge for this campaign")
    if config["models"][judge].get("kind") == "gemma4b":
        raise ValueError("Use a separate judge, not the Gemma 4B candidate")


def atomic_json(path, value):
    import tempfile
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False,
                                     encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
        name = f.name
    os.replace(name, path)


def code_identity():
    root = Path(__file__).parent
    return digest({p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in sorted(root.glob("*.py"))})
