"""Offline accounting of fit/test overlap. Never passes annotations to a reader."""
from collections import defaultdict
import json
from panels import HERE,catalog,digest
from jobs import get
from transport import layouts


def normalized(text):
    return digest(" ".join(text.casefold().split()))


def main():
    targets=get("transport_targets.json")
    assert [digest(t["qid"]) for t in targets]==get(HERE/"transport_ids.json")
    entries={r["qid"]:(r,f) for r,f in catalog()}
    sets=defaultdict(set)
    rows=get("transport.json")
    prompts=get("g/transport.job")["inputs"]
    lookup={(i,k):x for (i,k),x in zip(get("transport_indices.json"),prompts,strict=True)}
    touched=[]
    for i,(t,row) in enumerate(zip(targets,rows,strict=True)):
        r,f=entries[t["qid"]]
        bank=get(f)
        v,p=layouts(r,bank)
        assert row==dict(v,split=row["split"])
        assert all(lookup[i,k]==prompt for k,prompt in p.items())
        b=t["benchmark"]
        key=(b,row["split"])
        sets[key,"ids"].add(digest(t["qid"]))
        sets[key,"questions"].add(normalized(r["question"]))
        sets[key,"groups"].add(t["group_id"])
        ss=defaultdict(list)
        for x in bank:
            ss[x["metadata"]["session"]].append(x["memory"])
        src={s:normalized(" ".join(lines)) for s,lines in ss.items()}
        selected={src[bank[j]["metadata"]["session"]] for j in row["arms"]["full"]}
        sets[key,"visible_histories"].update(selected)
        sets[key,"histories"].update(src.values())
        if row["split"]=="test":
            touched.append((b,selected))
    out={}
    for b in ("locomo","longmemeval"):
        out[b]={}
        for name in ("ids","questions","groups","visible_histories","histories"):
            x=sets[(b,"fit"),name]
            y=sets[(b,"test"),name]
            out[b][name]=dict(fit=len(x),test=len(y),common=len(x&y))
        out[b]["test_with_session_from_fit_view"]=sum(bool(v&sets[(b,"fit"),"visible_histories"]) for k,v in touched if k==b)
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
