"""Allowlist-only packaging of generated material. Run on a restricted working copy."""
import gzip
import io
import json
import os
from pathlib import Path
import tarfile
import sys
from snapshot import ARCH, STUDY, LAB, digest, files
from jobs import get, sha, result
from board import identity
from luna import suite
from luna_score import answers
from preference import supervised
from probes_export import export

SYNTHETIC = {
    "g": set("""challenge_calendar challenge_plain discovery exchange factors fold_test localize
    mechanism operation parcel partition pivotal polarity raw_decisions revisions scope setscope
    states swap probe_plain probe_card probe_event probe_calendar probe_actor probe_atom probe_ledger
    probe_joined transfer_calendar transfer_joined transfer_plain""".split()),
    "r": set("mechanism scope setscope swap".split()),
    "j": {"operation", "polarity"},
}


def pack(label, entries):
    target = ARCH / "payload" / (label + ".tar.gz")
    with target.open("wb") as output, gzip.GzipFile(filename="", fileobj=output, mode="wb", mtime=0,
            compresslevel=6) as stream, tarfile.open(fileobj=stream, mode="w|") as tape:
        for name, content in sorted(entries.items()):
            assert not Path(name).is_absolute() and ".." not in Path(name).parts
            data = content if isinstance(content, bytes) else content.read_bytes()
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mode = 0o600
            tape.addfile(info, io.BytesIO(data))
    print(label, len(entries), target.stat().st_size, flush=True)


def main(root):
    os.umask(0o077)
    work = root / "snapshot"
    exp = work / "lab" / STUDY
    os.chdir(exp)
    spark = work / "spark"
    (ARCH / "payload").mkdir(exist_ok=True)
    workers = {}
    for name, folder in (("host", exp), ("spark", spark), ("precursor", work / "precursor")):
        for p in files(folder):
            if p.suffix in {".py", ".sh"} or p.name in {"ready.json", "preflight.json", "judge.sha256"}:
                if p.name == "preflight.json":
                    assert get(p)["text"] == "READY"
                workers["workers/" + name + "/" + str(p.relative_to(folder))] = p
    pack("workers", workers)
    generated = {}
    for role, tags in SYNTHETIC.items():
        for tag in tags:
            identity(role, tag)
            result(role, tag)
            for ext in ("job", "result", "progress"):
                name = f"{role}/{tag}.{ext}"
                p = spark / name
                if Path(name).exists() and ext != "progress":
                    assert digest(p) == digest(Path(name))
                generated[name] = p
    for folder in sorted(Path("luna_private").iterdir()):
        name = folder.name
        assert name in "discovery exchange factors operation parcel partition_screen pivotal revisions states twin".split()
        rows = answers(name)
        prompts = suite(name)
        assert len(rows) == len(prompts) == len(list(folder.glob("*.json")))
        generated["rendered/luna/" + name + ".inputs"] = json.dumps(prompts).encode()
        for i, row in enumerate(rows):
            assert set(row) <= {"text", "status", "input_sha", "model", "provider"}
            p = folder / f"{i}.json"
            generated[str(p)] = p
    for name, seed, shifted in (("train", 41079, False), ("probe", 715, False), ("shift", 90139, True)):
        inputs, _ = supervised(seed, 16, shifted)
        s = json.dumps(inputs)
        if name == "train":
            assert sha(s) == get("checkpoint.json")["train_input_sha256"]
        generated["rendered/choice/" + name + ".inputs"] = s.encode()
        generated["rendered/choice/" + name + ".labels"] = json.dumps([i%2 for i in range(len(inputs))]).encode()
    for name in """
        pair/train.inputs pair/train.labels pair/fresh.inputs pair/fresh.labels pair/fresh.decision
        pair/transfer.inputs pair/transfer.labels pair/transfer.decision pair/pair_receipt.json
        names/names.inputs names/names.decision names/vocab.json tune/probe.accuracy tune/shift.accuracy
        latent/operation.inputs latent/polarity.inputs latent/manifest.json latent/artifacts.json
        latent/latent_base.py readout/readout_receipt.json""".split():
        generated[name] = Path(name)
    pack("synthetic", generated)
    pack("states", {f"latent/{k}.npz": Path(f"latent/{k}.npz") for k in ("operation", "polarity", "patch")})
    heads = {}
    record = get("checkpoint.json")
    expected = {record["private_path_relative_to_DGX_study"]:record["sha256"]}
    for path, folder in [("pair_training.json", "pair"), ("readout_scores.json", "readout")]:
        receipt = get(path)["receipt"]
        assert receipt["parent"] == record["parent"]
        for item in receipt["files"].values():
            expected[folder + "/" + item["file"]] = item["sha256"]
    assert len(expected) == 6
    for name, code in expected.items():
        assert digest(spark / name) == code
        heads[name] = spark / name
    for info in get("contrast_heads.json").values():
        for name, code in info["receipt"].items():
            p = Path("contrast") / name
            assert digest(p) == code
            heads[str(p)] = p
    assert len(heads) == 21
    ridge = root / "work/generated/ridge"
    export(ridge)
    params = sorted(ridge.glob("*.npz"))
    assert len(params) == 38
    for p in params:
        heads["reconstructed/ridge/" + p.name] = p
    pack("heads", heads)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
