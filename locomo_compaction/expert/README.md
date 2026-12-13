# Offline blind review of natural proposals

The reviewer was a Codex AI agent separate from the constructor and online verifier. This is a single model assessment with fallible labels. No human adjudication was obtained. The reviewer had previously designed the development challenge fixture, implemented the lexical diagnostics, and seen source dialogue when preparing the pilot reference. The reviewer did not inspect the method key, traces, online judgments, benchmark QA or policy decisions for these judgments. Labels were assigned once from the blinded triples, before disclosure of the method mapping. The reviewer did not query any external service, Spark, or search source dialogue for a better match. Identical candidate and target strings can signal the type of proposal, so blinding cannot disguise every structural clue.

## Procedure

The review covered all 173 supplied triples and all 218 claimed candidate–target pairs. Each case used **only** the supplied local evidence for grounding. Other dialogue, evidence belonging to other cases, and the plausibility of a claim did not contribute. A failure can reflect a bad evidence pointer, an underspecified window, a stronger paraphrase or an incorrect statement. Do not turn local rejection rates into estimates of transcript-wide hallucination.

Following the AUDIT definition in `prompts.py`, the arrays in `labels.json` contain four fields.

1. G reports whether the evidence supports every assertion in the candidate. Omissions alone do not fail this check.
2. S reports whether each target is supported by the supplied local evidence, in target order.
3. R reports whether the candidate by itself fully conveys each target, in the same order. An identical standalone target and candidate have R=Y even if the target fails the evidence check.
4. A brief issue annotation records missing evidence, changed meaning, missing qualifiers or ambiguous wording. Fully supported cases ordinarily have an empty note.

Y requires support, N means partial, absent or contradicted, and U marks genuine ambiguity. Report dates provide a reference point for relative times. In particular, yesterday does not mean the reporting date. General engagement or encouragement does not automatically establish specific causation, certainty or motivation. An edge qualifies when G, S and R all equal Y for that pair. A fully valid candidate additionally requires all of its edges to qualify. There was no retry or feedback to construction.

## Effort and reproducibility

The AI reviewer inspected the triples in five windows and transcribed one decision row per case into `review.txt`. The first inspection command was initiated at 01:24:03 UTC on December 13, 2026. Shape validation finished at 01:25:22 UTC, about 79 seconds later by the host clock. This interval includes reading, annotation, file creation and validation. AI input/output tokens, incremental charges and exact model revision for this offline Codex interaction were unavailable. It should be accounted for separately from deployment. No extrapolated dollar or token charge was assigned.

The inspected prompt and repeated review command were run from `~/locomo_compaction`. To reproduce the five displays, substitute each indicated pair for A and B in the slice. The shell ran the Python block once per literal slice. When a single target equaled the candidate, the identical line was displayed only once.

```bash
sed -n '/^AUDIT=/,/^DIRECT=/p' prompts.py
sed -n '1760,1808p' handoff.md
# A:B = 0:30, 30:62, 62:95, 95:129, 129:173
python3 - <<'PY'
import json
data=json.load(open("expert/cases.json"))
print(len(data),sum(len(x[1]) for x in data.values()),sum(len(x[1])>1 for x in data.values()))
for k,(src,f,c) in list(data.items())[0:30]:
    print('\n',k,'SOURCE',*src,sep=' | ')
    print('TARGET',*f,sep=' | ')
    if [c]!=f: print('RESULT',c)
PY
python3 expert/validate.py | tee expert/validation.log
date -u
```

The last Python command rebuilds the machine-readable labels exactly from the recorded decisions. It cannot reproduce a fresh semantic review. It validates all IDs, judgment alphabets and lengths, required explanations and source/target symmetry for identical singleton texts. Hashes and denominators are in `validation.log`. No scores were used to revise labels.
