# Study 8 · Uncertainty-aware lifelong memory construction

[Decision](FINDING.md) · [Measured results](RESULTS.md) · [Mathematics](MATH.md) · [Experiment record](EXPERIMENTS.md) · [Reproduction](REPRODUCE.md) · [Downloadable interactive reader](REPORT.html)

The private study asks what needs to survive a provisional interpretation so a later statement can repair it. The best tested rule for a binary reference channel was to preserve all temporary identity mappings. Its advantage disappeared when corrections were self-contained and reversed when unreliable corrections were trusted. A learned policy did not show a general advantage. There is no general-life memory deployment claim.

### For a new reviewer

1. Read [the finding](FINDING.md), [related methods](lit/LITERATURE.md) and [the prospective decisions](plans/).
2. Inspect the [language audit](analysis/LANGUAGE_AUDIT.md), [direction-free shortcut](analysis/SYNTH_AUDIT.md) and the corrected [fork comparison](results/forks.csv). Keep the 72 initial and 48 confirmation articles separate from the 12 other repeated dyads. No human review was performed.
3. Trace a result through [inputs](stimuli.json), [frozen language outputs](results/predictions.json), [predictions by item](results/language_rows.csv), [Qwen records](qwen/), [paired external replays](results/external.csv), [state traces](results/external_states.json.gz) or [coding results](results/observed_codec.csv). The compressed trace files are JSON with gzip wrapping. Seeds and programs reconstruct unlogged snapshots.
4. Use the [runbook](REPRODUCE.md), [lab notes](LOG.md) and [file manifest](FILES.sha256). Open REPORT.html after downloading for the interactive version. The archive contains analysis outputs, small learned tables, model responses, reviews and executable code. Shared upstream checkpoints and public dataset files are referenced by revision and checksum.

A useful review question is “When does a later statement require a part of the source a compact record would discard? Separate the contribution of the update channel from the ranking model and ask whether keeping an explicit selector buys anything over a packed mapping.”
