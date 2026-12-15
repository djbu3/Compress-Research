"""Join the frozen execution, evaluation, training and failed-attempt catalogs."""
import csv
from pathlib import Path
import subprocess
import json
from snapshot import ARCH, BASE, STUDY, LAB, digest
from replay import PRIVATE, PUBLIC, EXP

EARLY = "runs/access-20261214"


def main():
    with (ARCH/"index/executions.csv").open() as f:
        records=list(csv.reader(f))
    with (ARCH/"index/chronology.csv").open("w") as f:
        out=csv.writer(f,lineterminator="\n")
        out.writerow(["commit","recorded_at","subject"])
        text=subprocess.check_output(["git","log",BASE,"--reverse","--format=%H%x09%aI%x09%s","--","."],
                                     cwd=LAB,text=True)
        for row in text.splitlines():
            out.writerow(row.split("\t",2))
    def add(stage,name,model,kind,n,status,path,note,h=""):
        records.append([stage,name,model,kind,n,status,path,h,note])

    audited=json.loads((ARCH/"index/replay_restricted.json").read_text())
    for filename,match in sorted(audited.items()):
        name=filename.removesuffix(".json")
        program = {**PRIVATE,**PUBLIC}.get(name,{"layers.svg":"plot_layers","LEADERBOARD.md":"describe"}.get(name))
        kind="report" if filename.endswith(".json") else "presentation"
        note=program or "original training summary"
        tier="restricted" if name in PRIVATE else "git"
        add("analysis",name,"see report",kind,"",match,STUDY+"/"+filename,tier+" replay | "+note,digest(EXP/filename))
    for tag in ("checkpoint","runtime"):
        p=EXP/(tag+".json")
        add("identity",tag,"see receipt","metadata","","verified",STUDY+"/"+p.name,
            "Checked against hardware and training receipts",digest(p))
    for role,folder,report in (("choice","tune","checkpoint"),("event","pair","pair_training"),
                               ("readout","readout","readout_scores")):
        info=json.loads((EXP/(report+".json")).read_text())
        info=info.get("receipt",info)
        for key,v in info.get("files",{"sft":{"file":"e4b-choice.safetensors","sha256":info.get("sha256")}}).items():
            add("supervision",role+"/"+key,info["parent"],"delta",{"choice":384,"event":512,"readout":80}[role],
                "saved","spark/"+folder+"/"+v["file"],report+".json | "+
                ("fit questions" if role=="readout" else "training prompts"),v["sha256"])
    for target,info in json.loads((EXP/"contrast_heads.json").read_text()).items():
        for key,h in info["receipt"].items():
            add("supervision",key,"Gemma E4B frozen","contrast fit",info["train_n"],"saved",
                "lab/"+STUDY+"/contrast/"+key,"Retrospective transfer to "+target,h)
    for file in ("replay.sh","aggregates.json","freeze.json"):
        add("access",file,"none","source audit","","preserved",EARLY+"/"+file,
            "Retrospective, no answer inference",digest(LAB/EARLY/file))
    for key,n,detail,loc in [
        ("operation",320,"three semantic targets, nine layers","latent/operation.npz"),
        ("polarity",512,"semantic transfer, nine layers","latent/polarity.npz"),
        ("patch",256,"three sites, matched and two controls","latent/patch.npz"),
        ("chrono",240,"prompt reliability, 80 fit questions","latent/chrono.npz"),
        ("intent",160,"recall and apply","latent/recall.npz"),
        ("context",400,"records removed, single session and empty instructions","context/context.json"),
        ("natural-edit",272,"136 distinct continuations in two directions","divergence/divergence.result"),
        ("external",160,"eight BEAM histories, four feature views","external/external.json")]:
        add("activations",key,"Gemma E4B frozen","forward or edit",n,"measured","lab/"+STUDY+"/"+loc,detail)
    for label,role,n,status,loc,details in [
        ("historical preflight","legacy",0,"blocked",EARLY+"/preflight.log","Unconfigured endpoints, no requests"),
        ("LME conversion","none","","interrupted",EARLY+"/interrupted","Partial banks retained separately"),
        ("LME rerank","none","","interrupted",EARLY+"/longmemeval-rerank.log","Repaired diagnostic in a new pass"),
        ("early comparison","none","","failed",EARLY+"/RESEARCH_LOG.md","Replacement rerank output absent on first comparison"),
        ("support review","offline",16,"review",EARLY+"/review_notes.json","Assignment rule in access research log"),
        ("order","g",32,"interrupted","spark/order.interrupted","Progress counter only, later job retained"),
        ("reader startup 1","r",0,"failed","spark/reader.log","Memory allocation"),
        ("reader startup 2","r",0,"failed","spark/reader2.log","KV cache allocation"),
        ("mechanism protocol restart","r",64,"stalled","spark/r_partial_attempt","64 of 3264, no result before guarded restart"),
        ("provisional sets","g",25,"superseded",STUDY+"/provisional","Three jobs retained, no result in this directory"),
        ("dev votes","j","","superseded",STUDY+"/vote_g_dev_0.job.screen-only","Three obsolete screen-only requests"),
        ("pivotal 1","g",0,"stalled",STUDY+"/RESEARCH_LOG.md","No first completed batch"),
        ("pivotal 2","g",0,"stalled",STUDY+"/RESEARCH_LOG.md","No first completed batch"),
        ("Luna readiness","luna",1,"reported",STUDY+"/MECHANISM.md","Console preflight only, no saved response file")]:
        add("attempt",label,role,"attempt",n,status,loc,details)
    with (ARCH/"EXPERIMENT_LEDGER.csv").open("w",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(records)
    print(len(records)-1,"ledger entries")


if __name__=="__main__":
    main()
