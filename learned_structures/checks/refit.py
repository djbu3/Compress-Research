"""Fit only the primary development model in memory. Never writes weights or scores."""
import time
import json
from pathlib import Path
import torch
import pointer
from trial import load
from cases import evaluate

def check():
    start = time.perf_counter()
    key = "ptrMask"
    stem = f"{key}_17_0.012"
    checkpoint = torch.load(Path("models") / f"dev_{stem}.pt", map_location="cpu", weights_only=True)
    dev = load(Path("results/search-dev") / (stem + ".gz"))
    agent, stats = pointer.fit(key, seed=17, lr=.012, steps=80, n=768)
    assert checkpoint["voc"] == agent.voc
    assert checkpoint["models"].keys() == agent.models.keys()
    tensors, elements = 0, 0
    for task, model in agent.models.items():
        actual = model.state_dict()
        expected = checkpoint["models"][task]
        assert actual.keys() == expected.keys()
        assert stats[task]["loss"] == dev["stats"][task]["loss"], task
        for name, value in actual.items():
            assert value.dtype == expected[name].dtype
            assert torch.equal(expected[name], value), (task, name)
            tensors += 1
            elements += value.numel()
    print("weights, vocabulary, losses matched", tensors, "tensors", elements, "elements")
    # Verify one non-held-out history. JSON round-trip turns tuple keys into stored arrays.
    observed = json.loads(json.dumps(evaluate(agent, key, {"id":1}, 0)[0]))
    expected = dev["rows"][0]
    for row in (observed, expected):
        for metric in ("load_ms", "write_ms", "search_ms"):
            del row["scores"][metric]
    assert observed == expected, "development history changed"
    print("matched state, steps, per-question and aggregate fields on seed", expected["seed"],
          "in %.3f s after imports" % (time.perf_counter() - start))

if __name__ == "__main__":
    check()
