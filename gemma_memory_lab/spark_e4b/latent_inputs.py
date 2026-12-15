"""Build a blind re-forward of the actual previous prompts. Never export objectives or verdicts."""
from pathlib import Path
from board import identity
from jobs import get,result,sha
from natural_ops import save
from operation import plan as training
from polarity import plan as transfer


def old(role,tag):
    identity(role,tag)
    ps=get(role+"/"+tag+".job")["inputs"]
    return {tuple(p):r["tokens_sha"] for p,r in zip(ps,result(role,tag),strict=True)}


def panel(name,method):
    job=get("g/"+name+".job")["inputs"]
    order=get("transport_indices.json" if name=="transport" else "intent_order.json")
    pairs={(i,k):p for (i,k),p in zip(order,job,strict=True)}
    return [pairs[i,method] for i in range(len(pairs)//4)]


def generate(include_natural=True):
    a,b,c=training()
    d,e=transfer()
    assert len(a)==160 and len(d)==256
    for tag,items,views in [("operation",a,("state","opposite")),("polarity",d,("state+","state-"))]:
        token_hashes=old("g",tag)
        inputs=[]
        for offset in range(0,len(items),4):
            for v in views:
                for case in items[offset:offset+4]:
                    p=case.prompts[v]
                    inputs.append([p,token_hashes[tuple(p)]])
        yield tag,inputs
    if not include_natural:
        return
    for tag,method in [("transport","chrono"),("intent","recall"),("intent","apply")]:
        token_hashes=old("g",tag)
        yield method,[[p,token_hashes[tuple(p)]] for p in panel(tag,method)]


def main():
    root=Path("latent")
    root.mkdir(exist_ok=True)
    for name,rows in generate():
        path=root/(name+".inputs")
        save(path,rows)
        print(name,len(rows),sha(path.read_text()))
    base=Path("pair/pair_base.py").read_text()
    assert "return tok,model.model.language_model,w,ids" in base
    (root/"latent_base.py").write_text(base.replace("return tok,model.model.language_model,w,ids",
        "return tok,model.model.language_model,model.lm_head.weight,ids"))


if __name__=="__main__":
    main()
