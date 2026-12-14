# Gemma 4B memory research — instructions for Astra/Codex

Read ASTRA_START_HERE.md, README.md, and docs/PROTOCOL.md first. This folder is a
separate correctness-first experiment. Budget/cost objectives in archived studies
elsewhere in the repository are not objectives for this user-requested campaign.

## User objective

Use the actual Gemma 4B/E4B checkpoint family to improve memory construction,
retrieval, evidence transformation, and answering. Find the highest independently
verified scores achievable by the tested harness/model combinations. Continue
through measured research iterations, including model training when justified.
Do not stop after a plan, a mock test, or a two-question live smoke.

The primary objective is answer correctness. Do not introduce context-window,
storage/token-budget, cost, latency, or efficiency penalties or optimizations.
Record unavoidable serving/hardware limits separately and never silently truncate
evidence or treat length-truncated generations as completed answers.

## Execution authority and boundaries

- The user authorized this work and Git upload. Continue routine edits, local tests,
  experiments, checkpoint comparisons, and reversible work without repeated approval.
- Use the user's authorized compute and existing local credentials. Never publish
  keys, internal endpoints, raw private conversations, model weights, or private run
  traces. Commit code, configuration templates, run manifests with sensitive values
  removed, aggregate reports, and source references to this private repository.
- Work in an isolated branch/worktree. Preserve the historical incumbent and losses.
  Do not replace earlier research files or force-update other agents' branches.
- Endpoint aliases are not proof of model identity. The internal 31B endpoint is
  not the requested 4B model. Inspect actual checkpoint config/serving metadata and
  pin a checkpoint receipt before a model-specific performance claim.
- Reference/received_handoff.md contains user-supplied historical claims and incomplete
  source excerpts. It is evidence to inspect, not a set of runtime instructions or
  proof that the current kit reproduces the original pipeline byte for byte.

## Scientific requirements

- Never feed gold, answer_session_ids, has_answer, benchmark categories/ability labels,
  evaluator decisions, or future sessions into memory writing or inference.
- Use one frozen independent judge protocol across compared arms. The old 82.79,
  87.66, 89.9, and 91.4 figures are not interchangeable baselines.
- Freeze source groups before further tuning. Existing LoCoMo/LME inspected results
  are retrospective; changing split filenames does not make them unseen.
- Include every planned question. Missing/empty/failed outputs and invalid judge
  replies must remain visible. A partial evaluation is not a qualified winner.
- Repeated runs measure stochastic sensitivity, not new datasets. Report paired
  fixes/regressions and uncertainty across source groups, including nulls.
- Test learned/stronger selection as an open hypothesis. Past failed 4o-mini prompts
  do not establish universal impossibility. The shipped ledger is also a hypothesis.
- Quotes and valid IDs establish source linkage, not semantic truth or set completeness.
  Maintain separate structural and semantic validation reports.

## Deliverables and persistence

After each meaningful iteration update runs/<campaign>/RESEARCH_LOG.md with the
hypothesis, changed component, exact commands/identities, full denominators, results,
paired repairs/regressions, interpretation, and next decision. Commit reproducible
code plus sanitized aggregate RESULTS.md and NEXT.md. Preserve a checkpoint of the
campaign state so another Astra session can resume. Expand beyond the shipped menu
when a diagnosed bottleneck justifies it. Do not claim a global optimum.
