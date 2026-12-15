# Handoff to the next authorized researcher

Read [README](README.md), [DISCOVERY](DISCOVERY.md), [NEGATIVE_RESULTS](NEGATIVE_RESULTS.md) and the [campaign decision](../runs/e4b-spark-20261214/DISCOVERY.md#campaign-decision) first. The user paused new experiments for archival. Continue scientific work only under a subsequent research assignment. This is a stable recovery point.

## Recover the state without a conversation transcript

1. Use the private branch research/gemma4b-memory-lab-20261214. Record the commit you received. Keep that checkout clean for verification. Create a separate worktree for new experiments. Run the Git-only steps in [REPRODUCE](REPRODUCE.md). Inspect [manifest](ARTIFACT_MANIFEST.csv) and [ledger](EXPERIMENT_LEDGER.csv) along with [the index guide](INDEX.md).
2. Distinguish the historical [starter assignment](../ASTRA_START_HERE.md), [source-only diagnostics](../runs/access-20261214/RESULTS.md) and the [actual live study](../runs/e4b-spark-20261214/RESULTS.md). Historical APEX, DPO weights and canonical mnemo campaigns are no longer prerequisites. There is no verified mapping from those historical model aliases to these results.
3. If authorized, restore the private copy. Rebuild the score files before changing the model or prompts. The [Spark research log](../runs/e4b-spark-20261214/RESEARCH_LOG.md) gives the chronological decisions and unsuccessful attempts. The [commit index](index/chronology.csv) lets you examine what was specified before looking at an outcome. The [mechanism notebook](../runs/e4b-spark-20261214/MECHANISM.md) contains predictions that failed. Keep those failures visible.
4. Treat every inspected panel as spent. LoCoMo and LongMemEval have prior exposure. LongMemEval grouping can be highly dependent. Check [source overlap](../runs/e4b-spark-20261214/transport_overlap.json) before claiming source-disjointness. The eight selected BEAM histories were new for the original evaluation and have since been analyzed. A different split name cannot restore blindness. The initial BEAM sample overlaps the distribution and was excluded from confirmation.

## Trace a natural failure

Choose a table and row from answer_audit.csv.gz, verify its panel and group in splits.csv and recover the matching target privately. For example, use confirmation, reserved_wide_0, a LoCoMo row that regressed from reserved_raw_0. Report how it was selected. Follow the row through each stage.

| Stage | Inspect |
|---|---|
| Source and cutoff | Original RAW file, question date and prepared sessions. Separate event time from report time, plans from completion and corrections from unrelated updates. Check whether a unique reference is justified. |
| Stored memory | [Source writer](../gemma_memory_lab/writer.py), [links](../gemma_memory_lab/links.py), matching bank source IDs. Check for false supersession, speaker leakage, loss of binding, missing members or duplicate mentions. |
| Retrieved records | [Panel assembly](../spark_e4b/panels.py), raw and linked IDs, the actual rendered request in the job and any wide or perspective transformation. The [trace implementation](../spark_e4b/trace.py) reconstructs views for offline inspection. |
| Brief and answer | If applicable, inspect the Gemma distillation result followed by the reader prompt. Compare the exact text and finish state with the raw control. Separate unsupported additions, refusal, invalid syntax, missing output and incomplete enumeration. |
| Judgment | Match each grade request by digest to its original candidate and reference. Check the [protocol](../spark_e4b/evaluate.py), primary verdict and repeats. Inspect time-equivalent answers and partial criteria. Document judge errors without retroactively swapping labels. |

Blinded construction and inference may use only the available source history and user question. Join gold, evidence labels, split supervision, ability categories and outcomes after inference or in expressly labeled supervised training and offline analysis. An oracle candidate, donor or answer is diagnostic. It is never a deployable input.

## A defensible next experiment

The results support testing when a change helps **the same question**. They do not yet justify deploying a probe, training a larger successor or claiming a general mechanism. First ask which natural cases differ between the two eligible actions and whether either action can repair the errors. Compute the always-choose baseline and an offline oracle ceiling. A tiny ceiling makes a selector a poor target.

If the ceiling is meaningful, preserve the available evidence and vary one proposed cause at a time. Examples include changing the owner while holding the event fixed, distinguishing action and report dates, and replacing a correction with a separate event. Verify that the expected answer either changes or stays invariant under the manipulation. Include a wording control, a record-removed control and appropriately unanswerable cases. A released candidate list changes the task. Measure discovery with candidates withheld before using supplied candidates diagnostically.

Freeze the question-only, output-confidence, fixed-action and calibrated controls before looking at fresh test results. Test whether a learned direction predicts the sign of the paired difference beyond those controls. Report within-source paired fixes and losses, failed rows, exact denominators, group-aware intervals, calibration and disagreement counts. Keep Qwen-reader, all-Gemma, API and supervised tracks distinct. The primary endpoint is independently verified answer correctness. Use training only for an identified weakness with adequate independent supervision. Preserve the losing checkpoints.

## Operational safeguards

Use [MODELS](MODELS.md) for the exact parent. Every new run needs a fresh work directory, receipt, job hashes, worker identity and versioned outputs. Respect the [restricted boundary](AVAILABILITY.md). The archive contains no reusable secrets. Never copy live environment files, source conversations, unrestricted logs or natural predictions into a commit. A rerun against a mutable provider must be identified as a separate run. Update the ledger, manifest, leaderboard, original tests, negative results and continuation instructions with each subsequent release.
