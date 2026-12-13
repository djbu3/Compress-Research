# Decisions and findings · 13 December 2026

Times in UTC for the current study. Older experiments remain in their own directories.

| Stage | What changed and why |
|---|---|
| Around 07:59–08:04 | Inspected the public branch and private archives, candidate traces, verifier failures and handoff. Preserved the seven exposed histories as a retrospective comparison. Froze [budget, information boundary and selection rules](PROTOCOL.md). |
| Pilot | The three-session input has only 11 eligible positive questions. The first event prompt with report dates could turn “yesterday” into the report day. Retained the failed pilot traces. Removed the timestamp from the generator input and prefixed it afterward. This was a design correction. Causal accuracy benefit unmeasured. |
| Development | Ran both local session writers and the same search variants on histories 26 and 30. Blinded readers coded each text independently. The energy spent on optimization in earlier work looked disproportionate to the choice actually left by verification. [Diagnostic](research/POOLS.md). |
| Around 08:17–08:20 | Froze [writers](WRITER-LOCK.md) before scaling. Wrote both comparison streams without questions and committed [ranking choices](LOCK.md) before computing their scores. Dev ranking was promising for selective pairing. A wider matched control cut the advantage below two points. |
| Comparison | Ran full chronological updates for 75 trajectories per history. The 1,000-token admission policy changed state far more often than old-first. Forced preservation of early records looks deceptively stable. Added temporal overlap diagnostics and two independent reader passes on selected deliveries. |
| Deployment | The date-factored archive exactly restored the baseline. A later alternating-speaker codec further reduced bytes without changing any passage. Replayed the standalone pair store with all 1,489 questions and measured live latency. Zero delivered-text mismatches across 2,670 scored query-method combinations. |
| Transfer | The independent 488-history LongMemEval-S run exposed differences between hitting a session and returning the marked messages. Extended with cached shortlists and a second CE run, then held pair rankings fixed. The benefit of returning the companion flipped at 256 tokens. [Controls](generalization/ENDPOINTS.md). |
| Post-hoc analysis | A simple half-budget rule largely preserved LoCoMo at 256 while helping LongMemEval relative to forced pairs. It lost at 128 on LoCoMo. No additional threshold selection. Rechecked the literature, tail precision, selected payloads and cap integrity. |
| Decision | Prefer reversible pair retrieval for short exchanges. Preserve the simpler singleton baseline for longer chunks. Retain event admission as an option under strict text budgets with explicit loss. Defer learned controllers, dual-price tuning and publication claims. |

No new question answers were generated. The archive is private because it contains dataset text, reference material and reviewer decisions. The older public release is unchanged.
