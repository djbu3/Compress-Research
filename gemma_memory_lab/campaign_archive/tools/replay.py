"""CPU-only verification of the campaign. Never submit jobs, contact APIs or train the LLM."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
from snapshot import LAB, ARCH, STUDY, digest

EXP = LAB / STUDY
PUBLIC = {
    "challenge":"challenge 568832 --score", "forecast_r":"scope_score r --first-test",
    "luna_twin":"luna_score", "attribution":"attribution", "fold_g":"fold_test --score",
    "fold_factor":"fold_factor --score", "localize_g":"localize --score", "residuals":"residuals",
    "pair_training":"pair_score", "pivotal_finite":"pivotal_score finite", "latent_semantic":"latent_score",
    "transfer":"probes --transfer plain calendar joined"
}
PRIVATE = {
    "choice_natural":"choose_score dev 1cc256003f9168a0b17af5ddb9782315507b0314eae214a33f614fd712a80735",
    "brief_audit":"audit_briefs", "contrasts":"effect", "slices":"slices", "review":"review_score",
    "count_bounds":"count_bounds RAW", "witness_audit":"witness_audit RAW",
    "transport_scores":"transport_score --raw RAW", "transport_overlap":"transport_audit",
    "transport_repeat":"transport_score --raw RAW --repeat", "source_position":"source_position",
    "readout_scores":"readout_score", "readout_repeat":"readout_score --repeat",
    "date_validity":"date_validity", "intent_scores":"intent_score --heads",
    "intent_repeat":"intent_score --heads --repeat", "latent_natural":"latent_natural",
    "latent_repeat":"latent_natural --repeat", "context_scores":"context_score",
    "divergence_scores":"divergence_score", "external_scores":"external_score",
    "contrast_heads":"contrast_head", "calibration_audit":"calibration_audit",
    "shared_dev":"consistent g dev screen repeat_panel",
    "shared_reserved":"consistent g reserved confirmation",
    "shared_fixed_dev":"consistent r dev fixed_dev",
    "shared_fixed_reserved":"consistent r reserved fixed_reserved",
    "selection":"select_method --freeze"
}
for name in ("probes","probes_early","probes_full"):
    PUBLIC[name] = "probes " + " ".join(json.loads((EXP/(name+".json")).read_text()))
for role in ("g","r"):
    for key in ("mechanism","scope","setscope","swap","warning"):
        PUBLIC[key+"_"+role] = ("warning_rule" if key=="warning" else key+"_score")+" "+role
    PRIVATE["counts_"+role]="natural_counts --score "+role
    PRIVATE["counts_warning_"+role]="warning_rule "+role+" --natural"
for role in ("g","luna"):
    for key, script in {"revisions":"revision_score","partition":"equal_score","states":"state_test --score",
                        "parcel":"parcel --score","discovery":"discovery_score","factors":"resolve_events --score",
                        "exchange":"exchange_score","pivotal":"pivotal_score"}.items():
        PUBLIC[key+"_"+role]=script+" "+role
for role in ("g","j","luna"):
    PUBLIC["operation_"+role]="operation_score "+role
    if role!="luna":
        PUBLIC["polarity_"+role]="polarity_score "+role
for name in "ops heads units extra witness spelled local session".split():
    PRIVATE["natural_"+name]="followup_score "+name
for panel in ("transport","intent"):
    PRIVATE[panel+"_opportunities"]="opportunities "+panel+" RAW"
    PRIVATE["preference_"+panel]="preference_audit "+panel
for panel in ("dev","reserved"):
    PRIVATE["trace_"+panel]="trace "+panel+" RAW"
    PRIVATE["trace_fixed_"+panel]="trace "+panel+" RAW --reader"
for name in ("dev_first","repeated","screen","repeat_panel","confirmation",
             "fixed_dev","fixed_reserved","sets_first","sets_repeat"):
    role = "r" if name.startswith("fixed") else "g"
    panel = "sets" if name.startswith("sets") else ("reserved" if name in ("confirmation","fixed_reserved") else "dev")
    tags = list(json.loads((EXP/(name+".json")).read_text()))
    PRIVATE[name] = "board "+role+" "+panel+" "+" ".join(tags)+" --save rebuilt.json"
    if name=="dev_first":
        PRIVATE[name]+=" --raw RAW"


def unpack(work):
    seen = set()
    for archive in sorted((ARCH/"payload").glob("*.tar.gz")):
        with tarfile.open(archive) as src:
            for item in src:
                assert item.isfile() and item.name not in seen
                seen.add(item.name)
                src.extract(item,work,filter="data")


def check(actual, expected, path=""):
    if actual == expected:
        return
    if isinstance(actual,dict) and isinstance(expected,dict) and set(actual)==set(expected):
        for k in actual:
            check(actual[k],expected[k],path+"/"+str(k))
    elif isinstance(actual,list) and isinstance(expected,list) and len(actual)==len(expected):
        for i,(a,b) in enumerate(zip(actual,expected)):
            check(a,b,path+"/"+str(i))
    else:
        raise ValueError("Mismatch at "+path[:150])


def run(private, temp, out):
    root = temp/"lab"
    src = root/"spark_e4b"
    shutil.copytree(LAB/"spark_e4b",src,ignore=shutil.ignore_patterns("__pycache__"))
    work = root/STUDY
    work.mkdir(parents=True)
    unpack(work)
    if private:
        for d in ("banks","data"):
            (root/d).symlink_to(private/"lab"/d,target_is_directory=True)
        shutil.copytree(private/"lab"/STUDY,work,dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__","*.log"))
    # Early scores are also inputs to later analyses. The executable and reference
    # copies live outside this scratch directory. Never use a user directory for work.
    for p in EXP.glob("*.json"):
        if p.stem in {*PUBLIC,*PRIVATE,"checkpoint","runtime","choice_probe","choice_shift"}:
            if p.stem!="selection":
                shutil.copyfile(p,work/p.name)
    scripts = {**PUBLIC, **(PRIVATE if private else {})}
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(map(str,[src,LAB])),
               PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1", PYTHONHASHSEED="0")
    results = {}
    for name,cmd in [*scripts.items(),("layers.svg","plot_layers"),("LEADERBOARD.md","describe")]:
        ref = EXP/(name if "." in name else name+".json")
        program,*args = cmd.split()
        original = work/ref.name
        if original.exists():
            original.rename(work/("before-"+ref.name))
        args = [str(private/"raw") if k=="RAW" else k for k in args]
        proc = subprocess.run([sys.executable, str(src/(program+".py")),*args],
                              cwd=work,env=env,capture_output=True)
        try:
            if proc.returncode:
                if os.environ.get("ARCHIVE_DEBUG")=="1":
                    sys.stderr.buffer.write(proc.stderr[-1300:])
                raise ValueError("exit "+str(proc.returncode))
            content = ((work/"rebuilt.json").read_bytes() if program=="board" else
                       original.read_bytes() if program=="select_method" else proc.stdout)
            if ref.suffix==".json":
                check(json.loads(content),json.loads(ref.read_bytes()))
            else:
                assert content==ref.read_bytes()
            results[ref.name]="exact bytes" if content==ref.read_bytes() else "exact parsed JSON"
            # Restore reference formatting because some later jobs check byte hashes.
            shutil.copyfile(ref,original)
        except (ValueError,AssertionError,OSError) as e:
            results[ref.name]="FAIL "+str(e)
            print(name,results[ref.name],flush=True)
            shutil.copyfile(ref,original)
    for tag in ("probe","shift"):
        file="choice_"+tag+".json"
        check(json.loads((work/"tune"/(tag+".accuracy")).read_text()),json.loads((EXP/file).read_text()))
        results[file]="exact parsed training receipt"
    print("Matched",sum(not v.startswith("FAIL") for v in results.values()),"of",len(results),flush=True)
    if out:
        out.write_text(json.dumps(results,indent=2,sort_keys=True)+"\n")
    if any(v.startswith("FAIL") for v in results.values()):
        raise SystemExit(1)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    p=argparse.ArgumentParser()
    p.add_argument("--private",type=Path,help="Path to restored restricted archive containing lab/ and raw/")
    p.add_argument("--record",type=Path,help="Optional output JSON with per-file verification")
    args=p.parse_args()
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix="memory-replay-") as d:
        run(args.private.resolve() if args.private else None,Path(d),args.record)
