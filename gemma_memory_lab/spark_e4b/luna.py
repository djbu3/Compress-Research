"""Direct OpenRouter requests. Only the synthetic study generators supply user content."""
import argparse
import asyncio
import json
import os
from pathlib import Path
from urllib import request,error
import ssl
from jobs import sha

MODEL="openai/gpt-6-luna"
URL="https://openrouter.ai/api/v1/chat/completions"


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None


def complete(pair,locked=True):
    path=Path.home()/".config"/"codex-openrouter"/"api-key"
    if not path.is_file() or path.is_symlink() or path.stat().st_uid!=os.getuid() or path.stat().st_mode&0o077:
        raise RuntimeError("Check credential storage permissions")
    key=path.read_text().strip()
    if not key or not key.isascii() or any(t.isspace() for t in key):
        raise RuntimeError("Malformed saved credential")
    data={"model":MODEL,"messages":[dict(role=k,content=s) for k,s in
          zip(("system","user"),pair,strict=True)],"stream":False}
    if locked:
        data["provider"]={"only":["openai"],"allow_fallbacks":False}
    headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"}
    req=request.Request(URL,json.dumps(data).encode(),headers,method="POST")
    client=request.build_opener(request.ProxyHandler({}),NoRedirect(),
                                request.HTTPSHandler(context=ssl.create_default_context()))
    try:
        with client.open(req,timeout=180) as response:
            r=json.load(response)
    except error.HTTPError as e:
        return dict(status="http_"+str(e.code))
    except (error.URLError,TimeoutError,OSError) as e:
        return dict(status="network_"+type(getattr(e,"reason",e)).__name__)
    except ValueError:
        return dict(status="non_json")
    meta={"model":r.get("model"),"provider":r.get("provider")}
    if not r.get("choices"):
        return dict(status="no_choices",**meta)
    choice=r["choices"][0]
    text=(choice.get("message") or {}).get("content") or ""
    valid=choice.get("finish_reason")=="stop" and isinstance(text,str) and text.strip()
    return dict(status="ok" if valid else "incomplete",text=text.strip() if valid else "",**meta)


def probe():
    r=complete(["Respond with the single word READY.","Confirm readiness."],locked=False)
    print(json.dumps({"requested":MODEL,"model":r.get("model"),"provider":r.get("provider"),
                      "status":r["status"],"exact_ready":r.get("text")=="READY"}))
    if r.get("text")!="READY" or r.get("model")!=MODEL:
        raise SystemExit(1)


def suite(name):
    if name=="twin":
        from mechanism import generate
        return [list(c.messages) for c in generate() if c.block<8 and c.overlap!="clean"
                and c.position==(c.block//4)]
    if name=="revisions":
        from revisions import make
        return [c.prompt for c in make()]
    if name=="partition_screen":
        from equal_total import make
        return [c.prompt for c in make(name)]
    if name=="states":
        from state_test import make
        return [p for i,k,p in make()[1] if i//8 in (0,2,5,7)]
    if name=="parcel":
        from parcel import plan
        return [v for i,k,v in plan(8)[1]]
    if name=="operation":
        from operation import plan
        return plan()[2]
    if name=="discovery":
        from discovery import plan
        return [v for i,k,v in plan(8)[1]]
    if name=="factors":
        from resolve_events import plan
        return [v for i,k,v in plan(4)[1]]
    if name=="exchange":
        from exchange import plan
        return [v for i,t,k,v in plan(16)[1]]
    if name=="pivotal":
        from pivotal import plan
        return [v for i,t,k,v in plan(12)[1]]
    raise ValueError(name)


def run_path(name):
    return Path("luna_private")/name


async def batch(name,parallel):
    inputs=suite(name)
    root=run_path(name)
    root.mkdir(parents=True,exist_ok=True,mode=0o700)
    from collections import Counter
    counts=Counter()
    sem=asyncio.Semaphore(parallel)
    async def one(i,pair):
        digest=sha(json.dumps(pair))
        path=root/(str(i)+".json")
        async with sem:
            if path.exists():
                row=json.loads(path.read_text())
                assert row["input_sha"]==digest
            else:
                for attempt in range(3):
                    row=await asyncio.to_thread(complete,pair)
                    if row["status"] not in {"http_429","http_500","http_502","http_503","http_504"}:
                        break
                    await asyncio.sleep(4**attempt)
                row.update(input_sha=digest)
                if row["status"]=="ok" and (row["model"]!=MODEL or row["provider"]!="OpenAI"):
                    row["status"]="identity_mismatch"
                tmp=path.with_suffix(".tmp")
                tmp.write_text(json.dumps(row))
                tmp.replace(path)
            counts[row["status"]]+=1
            if sum(counts.values())%16==0:
                print(name,sum(counts.values()),len(inputs),dict(counts),flush=True)
    await one(0,inputs[0])
    if counts["ok"]!=1:
        print("first request failed",dict(counts))
        raise SystemExit(1)
    await asyncio.gather(*(one(i,x) for i,x in enumerate(inputs) if i))
    print(name,"complete",dict(counts))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("suite",nargs="?",choices=["twin","revisions","partition_screen","states","parcel","operation","discovery","factors","exchange","pivotal"])
    p.add_argument("--parallel",type=int,default=8)
    args=p.parse_args()
    if args.suite:
        asyncio.run(batch(args.suite,args.parallel))
    else:
        probe()
