# Local trace explorer

Build the offline HTML from the project root after generating the traces and predictions.

```bash
python3 explorer.py pilot dev short prose eval
```

Open `EXPLORER.html` in a modern browser. The Python generator uses the standard library. All text and SVG are local. The viewer has no network dependencies, and its content security policy blocks external connections. It includes dialogue-derived material and predictions. Preserve attribution to Maharana et al., ACL 2024, and [the noncommercial license](offline/upstream/LICENSE.txt) when handling it.

Choose a run, conversation, storage policy and method. The first view opens at the last recorded update. Choose a session by number or by clicking the token or latency plot. Orange marks indicate an error, lossy selection or source fallback. Inspect the complete previous and current memories, the proposed facts and merge candidates, the screened and accepted coverage edges, solver decisions and generator responses. Candidate rows highlighted in green were chosen by the last solver pass. A continuation or source fallback can change the final text. Solver omissions describe the operational matrix. Independent fact retention must be read from the separate study results.

The QA panel shows the endpoint for the chosen trajectory regardless of the highlighted session. Pilot prefix results are labeled separately. It does not embed the reference answers or historical evaluation ledgers. Category 5 measures abstention. Question IDs are zero-based. The summary reports the mean score across available predictions for this single trajectory. The main report separately checks completeness and aggregates across conversations.

The builder verifies sequence numbers, arm identities, memory hash continuity and byte counts. It checks prediction memory digests, rejects duplicate question IDs and leaves missing QA panels empty. It never changes the original traces. If a job is still running the snapshot may be incomplete. Rebuild at the end of the run. Exact candidate signatures, unabridged prompts and the complete original matrices remain in the JSON logs.

## Isolated development checks

The following checks used development and pilot traces only. The smoke test exercises all five panels in a minimal Node DOM harness, including pagination on artificial labels. No browser rendering or live QA calls are part of these checks.

```bash
python3 explorer.py pilot dev short prose --no-qa --out /tmp/explorer-check.html
python3 - <<'PY'
from explorer import PAGE
from pathlib import Path
Path('/tmp/explorer-check.js').write_text(PAGE.split('<script>')[-1].split('</script>')[0])
PY
node --check /tmp/explorer-check.js
node explorer_smoke.js
```

The packaged viewer defaults to the frozen comparison. The final check `node explorer_verify.js` used all 1,338 updates and the real embedded predictions. It exercises DOM navigation without testing browser layout.
