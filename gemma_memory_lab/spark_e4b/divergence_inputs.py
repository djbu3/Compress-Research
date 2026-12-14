"""Reconstruct competing natural continuations. No labels, annotations or judgements."""
from pathlib import Path
from intent import METHODS
from intent_score import collect
from latent_inputs import panel
from natural_ops import save


def payload():
    data,answers=collect()
    prompts={m:panel("intent",m) for m in METHODS}
    out=[]
    for i in range(len(data)):
        assert all(answers[m][i]["status"]=="ok" and answers[m][i]["reason"]==106 for m in METHODS)
        out.append({"inputs":[[prompts[m][i],answers[m][i]["tokens_sha"]] for m in METHODS],
                    "texts":[answers[m][i]["text"] for m in METHODS[:2]]})
    return out


if __name__=="__main__":
    root=Path("divergence")
    root.mkdir(exist_ok=True)
    save(root/"natural.inputs",payload())
