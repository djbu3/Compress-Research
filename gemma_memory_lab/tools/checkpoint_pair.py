"""Run on the model host with stdlib Python. Only digests and model dimensions leave the process."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct


def sha(path):
    h = hashlib.sha256()
    before = path.stat()
    if not before.st_size:
        raise ValueError("Empty model artifact")
    with path.open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    after = path.stat()
    if (before.st_ino, before.st_mtime_ns, before.st_size) != (after.st_ino, after.st_mtime_ns, after.st_size):
        raise ValueError("Model artifact changed while hashing")
    return h.hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def tensors(path):
    with path.open("rb") as f:
        size, = struct.unpack("<Q", f.read(8))
        if size > min(path.stat().st_size - 8, 100_000_000):
            raise ValueError("Invalid safetensors header size")
        header = json.loads(f.read(size))
    header.pop("__metadata__", None)
    position = 0
    for t in sorted(header.values(), key=lambda v: v["data_offsets"]):
        start, stop = t["data_offsets"]
        if start != position or stop < start or any(type(n) is not int or n < 0 for n in t["shape"]):
            raise ValueError("Invalid tensor shape or offsets")
        position = stop
    if not header or position + 8 + size != path.stat().st_size:
        raise ValueError("Incomplete safetensors data")
    return header


def inspect(root, dpo=False):
    config = json.loads((root / "config.json").read_bytes())
    text = config.get("text_config") or config
    if text.get("model_type") not in {"gemma4", "gemma4_text"}:
        raise ValueError("Expected Gemma 4 text configuration")
    dims = {k: text[k] for k in ("hidden_size", "num_hidden_layers", "num_attention_heads",
                                  "num_key_value_heads", "vocab_size")}
    if not all(type(n) is int and n > 0 for n in dims.values()):
        raise ValueError("Missing model dimensions")
    tok = json.loads((root / "tokenizer_config.json").read_bytes())
    template = root / "chat_template.jinja"
    template_hash = sha(template) if template.is_file() else digest(tok.get("chat_template"))
    if not template.is_file() and not tok.get("chat_template"):
        raise ValueError("No chat template")
    if not any((root / f).is_file() for f in ("tokenizer.json", "tokenizer.model")):
        raise ValueError("Missing tokenizer")
    index = root / "model.safetensors.index.json"
    shards = sorted(root.glob("model*.safetensors"))
    if not shards or (len(shards) > 1 and not index.is_file()):
        raise ValueError("Missing model weights or shard index")
    actual, shapes = {}, {}
    for shard in shards:
        for name, value in tensors(shard).items():
            if name in actual:
                raise ValueError("Duplicate tensor across shards")
            actual[name] = shard.name
            shapes[name] = value["shape"]
    if index.is_file() and json.loads(index.read_bytes())["weight_map"] != actual:
        raise ValueError("Shard map differs from observed tensors")
    files = {p.name: sha(p) for p in sorted(root.iterdir()) if p.is_file()
             and p.suffix in {".safetensors", ".json", ".model", ".jinja", ".txt", ".py"}}
    count = sum(math.prod(shape) for shape in shapes.values())
    # A guard against grossly wrong sizes. Stored elements are not active parameters.
    if count >= 20_000_000_000:
        raise ValueError("Stored element count incompatible with reported small checkpoint")
    if dpo:
        if len(shards) != 4 or not template.is_file():
            raise ValueError("Reported Round 1 layout requires four shards and a template")
        tensors(root / "kvshared_from_base.safetensors")
        epoch = root.parent.parent
        for marker in ("DPO_COMPLETE.json", "MERGE_COMPLETE.json", "adapter/adapter_config.json"):
            path = epoch / marker
            if not isinstance(json.loads(path.read_bytes()), dict):
                raise ValueError("Invalid training receipt")
            files["epoch/" + marker] = sha(path)
        adapter = epoch / "adapter" / "adapter_model.safetensors"
        tensors(adapter)
        files["epoch/adapter/adapter_model.safetensors"] = sha(adapter)
    return {"model_type": text["model_type"], "dimensions": dims, "tensor_elements": count,
            "tensor_shapes_sha256": digest(shapes), "shards": len(shards),
            "weights_sha256": digest({p.name: files[p.name] for p in shards}),
            "template_sha256": template_hash, "sha256": files, "revision": digest(files)}


def compare(round1, base):
    a, b = inspect(round1, True), inspect(base)
    if a["dimensions"] != b["dimensions"]:
        raise ValueError("Checkpoint dimensions differ")
    if a["weights_sha256"] == b["weights_sha256"]:
        raise ValueError("Identical model weights cannot identify a comparator")
    adapter = json.loads((round1.parent.parent / "adapter/adapter_config.json").read_bytes())
    origin = adapter.get("base_model_name_or_path") or ""
    return {"round1": a, "comparator": b, "same_template": a["template_sha256"] == b["template_sha256"],
            "same_tensor_shapes": a["tensor_shapes_sha256"] == b["tensor_shapes_sha256"],
            "adapter_base_path_matches": bool(origin and Path(origin).is_absolute()
                                               and Path(origin).resolve() == base.resolve()),
            "status": "artifact_inventory_only",
            "requires_review": "Check E4B lineage, merge metadata, tokenizer and serving process before pinning."}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--round1", type=Path, required=True)
    p.add_argument("--base", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    result = compare(args.round1, args.base)
    with args.out.open("x") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
