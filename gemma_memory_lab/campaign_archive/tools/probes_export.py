"""Recover ephemeral ridge parameters, verifying their predictions on the recorded arrays."""
from pathlib import Path
import numpy as np
from jobs import get
from latent_score import read, ridge, targets, LAYERS, geometry, normalize
from transport_score import collect, evaluate
from context_score import checked


def export(root):
    data = read(("operation", "polarity", "chrono", "recall", "apply"))
    data.update(checked())
    root.mkdir(parents=True, exist_ok=True)
    rows, answers = collect()
    fit = [i for i, r in enumerate(rows) if r["split"] == "fit"]
    assert len(fit) == 80

    def fit_one(name, x, y, z, standard=False):
        mean = x.astype(float).mean(0)
        a = x - mean
        scale = np.maximum(a.std(0), 1e-7) * np.sqrt(a.shape[1]) if standard else None
        a = a / scale if standard else normalize(a)
        bias = y.mean(0)
        w = a.T @ np.linalg.solve(a @ a.T + np.eye(len(a)), y - bias)
        path = root / (name + ".npz")
        np.savez(path, mean=mean, scale=scale if standard else np.empty(0), bias=bias, w=w)
        with np.load(path, allow_pickle=False) as params:
            b = z - params["mean"]
            b = b / params["scale"] if params["scale"].size else normalize(b)
            pred = np.clip(b @ params["w"] + params["bias"], 0, 1)
        np.testing.assert_allclose(pred, ridge(x, y, z, standard), rtol=0, atol=1e-8)

    for j, layer in enumerate(LAYERS):
        fit_one(f"semantic-{layer}", data["operation"]["state"][:, j],
                targets("operation"), data["polarity"]["state"][:, j])
    x = data["chrono"]
    for repeat in (False, True):
        grades, _ = evaluate(rows, answers, get("transport_targets.json"), False, repeat)
        y = np.array([grades["chrono"][i] for i in fit], float)
        assert np.isfinite(y).all()
        key = "vote-" if repeat else "primary-"
        for j, layer in enumerate(LAYERS):
            fit_one(f"{key}layer-{layer}", x["state"][fit, j], y, data["apply"]["state"][:, j])
        for j, name in enumerate(("confidence", "margin", "entropy")):
            fit_one(key + name, x["metrics"][fit, j:j+1], y, x["metrics"][:, j:j+1], True)
        fit_one(key + "length", x["length"][fit, None], y, x["length"][:, None], True)
        fit_one(key + "geometry", geometry(x["state"][fit]), y, geometry(x["state"]), True)
    # The context control always used primary training labels, even in repeat evaluation.
    y, _ = evaluate(rows, answers, get("transport_targets.json"), False)
    j = LAYERS.index(30)
    fit_one("primary-absent-30", data["absent"]["state"][fit,j],
            np.array([y["chrono"][i] for i in fit]), data["empty_apply"]["state"][:,j])
