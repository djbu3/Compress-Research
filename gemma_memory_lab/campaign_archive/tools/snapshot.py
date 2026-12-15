"""Make an additive, private snapshot of lab artifacts on the authorized host.
Run only against a frozen study, with no other files in data/, banks/ or runs/.
No network, no cleanup, no publication.
"""
from pathlib import Path
import hashlib,shutil,os,json,sys,subprocess

BASE="a497edfae0b046f0049e95d12322dd88f70b691a"
STUDY="runs/e4b-spark-20261214"
RAW_FILES=["locomo/locomo10.json","longmemeval-s/longmemeval_s_cleaned.json","beam/chat.json","beam/probes.json"]
LAB=Path(__file__).resolve().parents[2]
ARCH=LAB/"campaign_archive"


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def files(root):
    for path in sorted(root.rglob("*")):
        if "__pycache__" not in path.parts and path.is_file():
            if path.is_symlink():
                raise ValueError("Unexpected link inside an artifact directory")
            yield path


def copy(p,q):
    if not q.exists():
        q.parent.mkdir(parents=True,exist_ok=True)
        with p.open("rb") as r, q.open("xb") as w:
            shutil.copyfileobj(r,w)
    if digest(q)!=digest(p):
        raise ValueError("Preserve both versions under different roots")


def main():
    os.umask(0o077)
    dst=Path(sys.argv[1]).resolve()
    if dst.is_relative_to(LAB):
        raise ValueError("The restricted copy must be outside the repository")
    dst.mkdir(exist_ok=True,parents=True)
    raw=Path(sys.argv[2])
    for name in RAW_FILES:
        copy(raw/name,dst/"raw"/name)
    # Preserve the original tracked study, even after later changes to documents.
    listing=subprocess.check_output(["git","ls-tree","-r","--name-only",BASE,"."],cwd=LAB,text=True)
    if len(listing.splitlines())!=329:
        raise ValueError("Original campaign tree unavailable")
    for name in listing.splitlines():
        q=dst/"lab"/name
        data=subprocess.check_output(["git","show",BASE+":gemma_memory_lab/"+name],cwd=LAB)
        q.parent.mkdir(exist_ok=True,parents=True)
        if not q.exists():
            with q.open("xb") as f:
                f.write(data)
        if data!=q.read_bytes():
            raise ValueError(name)
    for name in ("runs","data","banks"):
        for p in files(LAB/name):
            rel=p.relative_to(LAB)
            if rel.as_posix() not in listing.splitlines():
                copy(p,dst/"lab"/rel)
    print("Snapshot verified",sum(1 for _ in files(dst/"lab")),"lab files")


if __name__=="__main__":
    main()
