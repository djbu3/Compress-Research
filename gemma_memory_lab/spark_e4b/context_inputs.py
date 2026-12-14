"""No-record and single-session controls for the hidden correctness predictor."""
from pathlib import Path
from intent import forms
from latent_inputs import old,panel
from jobs import get
from natural_ops import save


def inputs():
    chrono=panel("transport","chrono")
    empty=[forms(r,p[1])["empty_recall"] for r,p in zip(get("transport.json"),chrono,strict=True)]
    yield "absent",[[p,None] for p in empty]
    for name,arm in [("transport","only"),("intent","empty_recall"),("intent","empty_apply")]:
        hashes=old("g",name)
        yield arm,[[p,hashes[tuple(p)]] for p in panel(name,arm)]


if __name__=="__main__":
    root=Path("context")
    root.mkdir(exist_ok=True)
    for name,rows in inputs():
        save(root/(name+".inputs"),rows)
