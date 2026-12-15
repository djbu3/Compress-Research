# Gemma 4 E4B memory research archive

This is the campaign handoff for research/gemma4b-memory-lab-20261214, frozen at the last research commit [a497edf](https://github.com/djbu3/Compress-Research/commit/a497edfae0b046f0049e95d12322dd88f70b691a). The archive adds no benchmark observations. The objective throughout the Spark work was verified answer correctness.

## Where to start

| Question | Starting point |
|---|---|
| What should a new researcher do first? | [ASTRA_CONTINUE](ASTRA_CONTINUE.md) |
| What happened and in what order? | [Execution and analysis ledger](EXPERIMENT_LEDGER.csv), [commit chronology](index/chronology.csv), [source log](../runs/access-20261214/RESEARCH_LOG.md), [Spark log](../runs/e4b-spark-20261214/RESEARCH_LOG.md) |
| What was measured? | [Discoveries](DISCOVERY.md), [leaderboard](LEADERBOARD.md), [full score tables](../runs/e4b-spark-20261214/LEADERBOARD.md) |
| Which explanations survived? | [Mechanisms and mathematics](MECHANISM.md), [negative results](NEGATIVE_RESULTS.md), [literature and novelty](RELATED_WORK.md) |
| Can I rerun it? | [Reproduction and verification](REPRODUCE.md), [model identities](MODELS.md), [data and omissions](AVAILABILITY.md) |
| Where is each file? | [SHA-256 manifest](ARTIFACT_MANIFEST.csv), [table definitions](INDEX.md) |

## Three distinct systems

1. The [received historical account](../reference/received_handoff.md) describes mnemo, campaign artifacts and a Round 1 DPO checkpoint reportedly under `experiments/2026-11-13_luna_harness_test/runs/2026-11-17_dpo_run/epoch1/checkpoint/model`. This campaign never authenticated those weights, their 4B identity, a base/SFT comparator, or the original scoring service. Historical numbers are incomparable. The original assignment is preserved. Those dependencies were withdrawn.
2. The [initial lab](../README.md) added a standalone harness, separation of evaluation fields and time cutoffs. The [first retrospective study](../runs/access-20261214/RESULTS.md) tested occurrence recovery without live answers. The original doctor was blocked. Its zero scored answers are accurate for that phase.
3. The [independent Spark study](../runs/e4b-spark-20261214/RESULTS.md) used a pinned public Gemma 4 E4B IT, an optional fixed Qwen reader and an independent Qwen judge. A direct raw-turn control defines the incumbent within each reader and panel. Synthetic GPT-6 Luna experiments were exploratory. Speaker links, event/temporal representations, natural QA, counterfactual operations, supervised output heads, internal states and activation interventions were all tested. The public backbone stayed frozen.

For the frozen all-Gemma comparison the wider linked timeline reached 30/60 on LoCoMo and the perspective filter reached 28/60 on LongMemEval-S. The central limitation is that forecasting which questions are difficult did little to identify which change would improve a given answer. The BEAM examination weakened the cross-dataset forecast claim further. No trained policy was adopted.

## Archive boundary

The Git checkout contains complete controlled inputs and saved outputs, scripts and exact prompt templates, de-identified outcome tables, learned deltas, synthetic arrays and forecasts. Full natural prompts, answer text, source conversations and natural hidden states remain in an access-controlled recovery copy. The manifest records both levels, including failed and superseded material. Restricted data and the three original model distributions require separate authorization. Follow [AVAILABILITY](AVAILABILITY.md) before handling those files.

The four historical reports in the Spark run directory remain canonical. The files here give a reading order, cross-study qualifications, and a route to the exact experiments. Use the archive tools from a matching checkout. They are offline unless a historical live-launch command is explicitly invoked.
