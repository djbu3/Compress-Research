"""Prepare generated prompts in exactly the original order, with no per-scene list."""
from pathlib import Path
from jobs import get
from exchange import PEOPLE
from pivotal import plan
from natural_ops import save


def main():
    root=Path("names")
    root.mkdir(exist_ok=True)
    vocab=PEOPLE+["UNKNOWN"]
    save(root/"vocab.json",vocab)
    inputs=[v for i,t,k,v in plan()[1]]
    assert get("g/pivotal.job")=={"seed":17,"inputs":inputs}
    save(root/"names.inputs",inputs)
    source=Path("pair/pair_base.py").read_text()
    assert '("YES","NO")' in source
    source=source.replace('("YES","NO")','get("vocab.json")').replace("assert all(len(c)==1 for c in choices)",
                 "assert all(c for c in choices)")
    (root/"name_base.py").write_text(source)


if __name__=="__main__":
    main()
