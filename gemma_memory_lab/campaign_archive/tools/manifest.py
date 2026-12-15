"""Manifest builder and offline verifier. No raw prompts or credentials are printed."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile
from snapshot import ARCH, LAB, BASE, STUDY, digest, files

TARGET=ARCH/"ARTIFACT_MANIFEST.csv"
HEAD="origin path bytes sha256 availability locator purpose".split()
HOSTS=("spark","precursor","reader","judge")
RELEASE=Path("campaign_archive")


def tracked():
    s=subprocess.check_output(["git","ls-files","--","."],cwd=LAB,text=True)
    return [LAB/x for x in s.splitlines() if LAB/x!=TARGET]


def purpose(name):
    p=Path(name)
    suffix=p.suffix
    if "interrupted" in name or "provisional" in name or "screen-only" in name:
        return "incomplete or superseded artifact"
    if "__pycache__" in name or name.startswith("parts/") or name.endswith(".part"):
        return "transient cache or partial download"
    if "lab/banks/" in name or name.startswith("banks/"):
        return "stored source memory"
    if name.startswith("data/") or "100k.parquet" in name:
        return "benchmark material"
    if "target" in name or "labels" in name:
        return "evaluation or training labels"
    if "receipt" in name or "manifest" in name:
        return "identity or integrity record"
    return {".job":"ordered model prompts", ".result":"predictions or judgments", ".decision":"model decisions",
            ".inputs":"rendered inputs", ".progress":"progress counter", ".py":"implementation or test",
            ".sh":"execution script", ".log":"execution log", ".json":"structured input, report or configuration",
            ".npz":"arrays for analysis", ".npy":"fitted head", ".safetensors":"trained delta",
            ".md":"documentation", ".svg":"scientific figure", ".png":"figure preview",
            ".csv":"index", ".gz":"compressed portable data"}.get(suffix,"supporting file")


def inventory():
    for p in tracked():
        path=str(p.relative_to(LAB))
        yield ["git",path,p.stat().st_size,digest(p),"git",path,purpose(path)]
    for p in sorted((ARCH/"payload").glob("*.tar.gz")):
        with tarfile.open(p) as tape:
            for item in tape:
                assert item.isfile() and not Path(item.name).is_absolute() and ".." not in Path(item.name).parts
                body=tape.extractfile(item)
                h=hashlib.file_digest(body,"sha256").hexdigest()
                role="recomputed from archived observations" if item.name.startswith("reconstructed/") else purpose(item.name)
                yield ["member",item.name,item.size,h,"git-member",str(p.relative_to(LAB))+"!"+item.name,role]


def restricted(root):
    for key in ("lab","raw","spark","precursor"):
        for p in files(root/key):
            yield key,str(p.relative_to(root/key)),p.stat().st_size,digest(p)


def remote(path):
    return [tuple(json.loads(line)) for line in path.read_text().splitlines()]


def create(root):
    listing=list(inventory())
    links={r[3]:r[5] for r in reversed(listing)}
    named={(r[3],Path(r[1]).name):r[5] for r in listing if r[0]=="member"}
    originals={(k,n):(s,h) for k,n,s,h in restricted(root/"snapshot")}
    assert Counter(k for k,n in originals)==dict(lab=4791,raw=4,spark=743,precursor=24)
    for key,path,size,h in remote(root/"work/remote.jsonl"):
        if (key,path) in originals:
            assert originals[key,path]==(size,h)
        else:
            assert key in ("reader","judge") or path.startswith(("parts/","model/","__pycache__/"))
            originals[key,path]=(size,h)
    assert len(originals)==5846
    for (key,path),(size,h) in sorted(originals.items()):
        desc=purpose(path) if key!="raw" else "authorized benchmark source"
        locator=key+"/"+path
        if key in ("reader","judge") or path.startswith("model/") and not path.endswith(".part"):
            mode="model-reference"
            desc="pinned third-party checkpoint file"
        elif path.startswith(("parts/","__pycache__/")) or path.endswith(".part"):
            mode="host-only"
        elif key=="lab" and (LAB/path).is_file() and path in git_names and digest(LAB/path)==h:
            mode,locator="git",path
        elif key=="lab" and path in git_names:
            mode,locator="git-history",BASE+":gemma_memory_lab/"+path
        elif (h,Path(path).name) in named:
            mode,locator="git-member",named[h,Path(path).name]
        elif h in links and size>0 and (Path(path).name==Path(links[h].split("!")[-1]).name or
                                        Path(path).suffix in {".py",".sh",".json",".npz",".decision"}):
            locator=links[h]
            mode="git-member" if "!" in locator else "git"
        else:
            mode="private-snapshot"
        listing.append([key,path,size,h,mode,locator,desc])
    package=root/"private.tar.gz"
    listing.append(["backup","private.tar.gz",package.stat().st_size,digest(package),
                    "private-snapshot","private.tar.gz","restricted recovery copy"])
    with TARGET.open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(HEAD)
        w.writerows(listing)


def model_check(index):
    read=lambda p:json.loads(p.read_text())
    src=LAB/"spark_e4b"
    model=read(src/"receipt.json")
    reader=read(src/"reader_receipt.json")
    for k,base,rec in (("spark","model/",model),("precursor","model/",model),("reader","",reader)):
        for name,h in rec["hashes"].items():
            assert index[k,base+name][1]==h
    cfg=read(LAB/STUDY/"runtime.json")
    judge=cfg["judge"]
    for k,name in (("config","config.json"),("tokenizer","tokenizer.json"),("chat_template","chat_template.jinja")):
        assert index["judge",name][1]==judge[k+"_sha256"]
    for i,h in enumerate((src/"judge.sha256").read_text().splitlines(),1):
        assert index["judge",f"model-{i:05}-of-00003.safetensors"][1]==h
    receipts = [("tune",read(LAB/STUDY/"checkpoint.json")),("pair",read(LAB/STUDY/"pair_training.json")["receipt"]),
                ("readout",read(LAB/STUDY/"readout_scores.json")["receipt"])]
    assert receipts[0][1]["parent_weights_sha256"]==model["hashes"]["model.safetensors"]
    for folder,rec in receipts:
        assert rec["parent"]==model["model"]+"@"+model["revision"]
        items=rec.get("files",{"choice":dict(file="e4b-choice.safetensors",sha256=rec.get("sha256"))})
        for v in items.values():
            assert index["member",folder+"/"+v["file"]][1]==v["sha256"]
    for value in read(LAB/STUDY/"contrast_heads.json").values():
        for filename,h in value["receipt"].items():
            assert index["member","contrast/"+filename][1]==h


def verify(private=None,host=None,backup=None,history=False):
    with TARGET.open() as f:
        rows=list(csv.reader(f))
    assert rows.pop(0)==HEAD
    index={(k,p):(int(s),h) for k,p,s,h,*_ in rows}
    assert len(index)==len(rows)
    local={loc:(s,h) for k,p,s,h,mode,loc,desc in inventory()}
    assert local=={loc:(int(s),h) for k,p,s,h,mode,loc,desc in rows if k in ("git","member")}
    for k,p,s,h,mode,loc,_ in rows:
        if mode in ("git","git-member"):
            assert local[loc]==(int(s),h)
        elif history and mode=="git-history":
            data=subprocess.check_output(["git","show",loc],cwd=LAB)
            assert (len(data),hashlib.sha256(data).hexdigest())==(int(s),h)
    model_check(index)
    if private:
        assert {(k,p):(s,h) for k,p,s,h in restricted(private)}=={
            (k,p):(int(s),h) for k,p,s,h,mode,*_ in rows
            if k in ("lab","raw","spark","precursor") and mode not in ("model-reference","host-only")}
    if backup:
        assert index["backup","private.tar.gz"]==(backup.stat().st_size,digest(backup))
    if host:
        assert {(k,p):(s,h) for k,p,s,h in remote(host)}=={
            k:v for k,v in index.items() if k[0] in HOSTS}
    print("Manifest verified",dict(Counter(k for k,*_ in rows)))
    print("Original file locations",dict(Counter(r[4] for r in rows if r[0] not in ("git","member","backup"))))
    print("Checks",dict(restored=bool(private),spark_inventory=bool(host),backup=bool(backup),history=history))
    print("Manifest SHA-256",digest(TARGET))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    ap=argparse.ArgumentParser()
    for name in ("create","private","host","backup"):
        ap.add_argument("--"+name,type=Path)
    ap.add_argument("--history",action="store_true")
    opt=ap.parse_args()
    if opt.create:
        git_names={str(p.relative_to(LAB)) for p in tracked()}
        create(opt.create)
    verify(opt.private,opt.host,opt.backup,opt.history)
