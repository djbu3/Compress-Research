# Astra: optimize Gemma 4B memory QA

> **Campaign handoff, 15 December 2026.** Start with the [archive](campaign_archive/README.md),
> [successor instructions](campaign_archive/ASTRA_CONTINUE.md) and
> [replay checks](campaign_archive/REPRODUCE.md). The completed Spark work used public
> Gemma 4 E4B IT. The original mnemo/DPO assignment below is historical. Its access
> requirements were withdrawn and its scores are outside the Spark comparisons.

## The assignment

The user wants you to use **Gemma 4B**, including the reported Round 1 DPO checkpoint,
to find a substantially better memory system and harness through actual experiments.
Your goal is verified answer correctness. This is not a request to optimize a token
budget or to write another speculative proposal. Take ownership of the research,
implement changes, run them, investigate regressions, and save reproducible findings.

This package gives you a working starting point, not a proven winner. Tests use fake
servers and synthetic cases. No real Gemma/LoCoMo/LME/BEAM gain has been measured by
the author of this package. The source handoff reports historical results; preserve
their identity and do not relabel them as new runs.

## 1. Recover and verify the actual local system

Locate the canonical local mnemo worktree (`pdca-1`, reported commit `0b8a885`) and
the campaign artifacts mentioned in reference/received_handoff.md. The historical
repository reportedly has no remote; this package does not pretend to contain its
complete tree. Inspect its AGENTS.md if present and verify the actual code identity.

The reported incumbent is under the user's APEX workspace:

```text
experiments/2026-11-13_luna_harness_test/runs/
2026-11-17_dpo_run/epoch1/checkpoint/model
```

Inspect config.json, tokenizer/chat-template files, adapter/merge metadata, and the
running server. Confirm the **4B/E4B family**, not the separate 31B model. Hash the
checkpoint metadata and weights/index using the local identity procedure. Locate
the corresponding SFT/base comparator. Do not guess a Hugging Face model ID.

Use the existing authorized local service or serve the checkpoint in the installed
environment with a distinct model alias. Check that nonempty final `content` is
returned and that thinking-only or length-truncated responses fail explicitly.
The example chat_template_kwargs disables thinking where the server supports that
option; verify the installed server/template rather than assuming it took effect.

Fill .env privately and configs/local.json from the template. Pin model revisions,
the exact judge, and embedding identity. Keep private endpoints and keys out of Git.
Run the tests and a real preflight. The smoke establishes transport, not accuracy.

## 2. Establish the incumbent under one evaluation protocol

Use the exported campaign questions.json and matching *_bank.json files first.
They may contain campaign_answer; `stored_campaign` rejudges those answers without
sending them to any inference model. Compare with a fresh Round 1 brief run.

Reconcile differences before claiming reproduction: exact qids, bank producer,
model/checkpoint, reader, judge, prompt hashes, extraction source, exclusions, and
generation failures. The current package uses newly implemented prompts/harnesses;
it is not automatically a bit-exact reproduction of canonical mnemo.

Use the same independent judge for both arms. The Mem0 and BEAM prompts included
here were extracted from the provided email; their computed hashes are recorded.
They are not claimed identical to the canonical local prompt hashes. If using the
canonical local files instead, configure and hash them, then rejudge every arm.

## 3. Diagnose the most repairable failure before a broad search

Run these controlled tests with previously correct controls as well as failures:

1. Remove synthetic profile_update cards from a frozen candidate set while keeping
   the source facts, reader and judge fixed. These cards may incorrectly imply that
   coexisting facts replace each other. Removing them is an ablation, not a proof
   every update card is wrong.
2. Give the current reader verified sufficient source evidence on an offline
   diagnostic panel. Then organize the same evidence by event, scope, time, and
   status. Oracle source labels are diagnostics only, never runtime inputs.
3. Correct temporal precision/anchors, then compare original briefs with fresh
   briefs generated from the corrected evidence. Query-dependent briefs are a
   read-time transformation; persistent annotations are a write-time intervention.
4. Measure source -> bank -> retrieved evidence -> brief -> answer losses using
   semantic support and complete evidence sets, not gold-token substring presence.

## 4. Search harnesses and model roles

Start from the provided matrix, then adapt on development data. Compare direct
evidence, Gemma brief, q0-anchored decomposition, combined source+brief, and the
source-linked ledger with an explicit semantic check and deterministic operations.
Keep negative results. The ledger may fail with a small model; measure that.

Run distinct tracks:

- Fixed reader: change Gemma 4B checkpoint and memory/harness while holding the reader.
- All Gemma 4B: use Gemma for extraction/planning/distillation/reading, separate judge.
- Model ceiling: change only a diagnosed weak role to an available stronger model.
  Identify this as a comparator, not an improvement of the 4B-only condition.

Compare known 4B base/SFT and Round 1 DPO before training a successor. Do not treat
the 31B calibration-panel scores as full-benchmark evidence or as a 4B checkpoint.

Useful extensions include relation-aware source selection, event identity recovery,
typed corrections, query-specific evidence completion, and verification of plans
versus completed events. Do not restrict yourself to depth/prompt sweeps. A router
should predict action benefit from question+evidence, not rely on hidden category labels.

## 5. Improve the model when the diagnostics justify it

If verified evidence rescues the existing reader, prioritize retrieval and evidence
construction. If sufficient evidence still defeats it, test stronger reading or
train the specific semantic decision. Build source-checked training targets for
coexistence vs replacement, plan vs completion, event/report time, binding, evidence
entailment, and complete evidence sets. Prefer supervised verified targets first;
then evaluate DPO/RL using independently checked preferences or correctness rewards.
Do not train on the confirmation set or accept judge utility as proof of factuality.
See docs/TRAINING.md. Existing local training code may be reused after inspection;
no unverified trainer or unavailable weights are bundled here.

## 6. Confirm and deliver

Repeat promising development comparisons, freeze the method, and evaluate fresh
source-disjoint material. The previously inspected LoCoMo/LME split is retrospective.
Keep baseline and candidate denominators identical, score actual failures, and report
paired fixes/regressions. BEAM ability labels are diagnostic-only at runtime.
Run full benchmarks only after the candidate clears the causal tests; evaluate
cross-benchmark behavior before claiming a general memory improvement.

Deliver: best observed configuration per benchmark and role track; exact checkpoint
receipts; matched-judge incumbent comparison; independent error review; runnable
commands; sanitized results and research log; all important nulls; the next action.
Continue beyond the first grid if the evidence supports another meaningful mechanism.
If access or hardware blocks a run, give the exact blocker and keep completing all
offline work. Never report the mocked tests as live benchmark progress.
