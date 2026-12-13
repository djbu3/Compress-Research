# Independent source panel for complete chains

The outcome here is **sampled audited retention**. Each conversation has 18 fixed targets. Each chronological third contributes six targets from two sessions, including the last session of that third. The separate three-session pilot has its own ledger. Use `conv-41.json` for the complete chain and `conv-41-pilot.json` only for the pilot.

The seven retrospective evaluation histories contribute 126 facts, including 51 with time or duration tags and 43 with modality tags. Tags can overlap. All ten histories contribute 180 targets. The price of this narrow sample is substantial sampling uncertainty. Results describe this panel. There is no probability-based extrapolation to every statement made in the dialogues.

## What was sampled

1. Sort nonempty sessions by the numeric order used by the data adapter. Split the sequence at floor(N/3) and floor(2N/3). In each third use the lower median session and the last session.
2. Within each selected session, order the text turns by SHA-256 of `17|{sample_id}|{dia_id}`. Create three stable priority orderings using temporal and first-person cues, modality and first-person cues, and first-person cues alone. See `frame.py` for the exact lexicons. Take the union of the leading five positions in each order. The cue lexicons only suggest turns to inspect.
3. A Codex subagent read these turns and consulted additional turns within the same sessions to resolve references. It selected three distinct primary turns per session from the shortlist and wrote one self-contained assertion from each. The selection emphasized substantive personal statements, dates, attitudes and intended actions over generic greetings, thanks, questions, speculative statements about others and ambiguous references. This last choice is judgmental. `authored.txt` freezes the exact choices, including secondary turn IDs needed for interpretation. It is the reproducible input to the assembly step.
4. The target text encodes required qualifiers. The exact source turn, speaker, session timestamp and any linked context survive alongside the claim. Relative time remains tied to the reported date. `reported_at` is provenance and is required for retention only where the claim itself demands a time. The checks require every primary turn to fall within the deterministic shortlist, require its speaker's name in the claim, resolve source IDs, copy exact excerpts and verify counts, order and hashes. These mechanical checks do not validate meaning. The author also reviewed claims against their sources during drafting. No second independent human review was performed.

Only the text-only session views were used to create the panel. The preliminary inventory read session counts and dates from the public conversation objects. No questions, answers, QA evidence, supplied summaries, captions, candidate memories or method outcomes guided target selection. The authoring agent had inherited general handoff and project context, including isolated examples from earlier work. The frozen claims predate examination of any run output by their author. `ledger/` is evaluator storage. Do not expose it to memory construction or the answerer.

## Estimand and scope

Weight each claim in a conversation equally, with 1/18 per target at the endpoint, and each evaluation conversation equally, with 1/7. There is no extra weight for multi-tagged items. Within a prefix, include only targets whose source session has occurred. Count new acquisition on a target's source session only. Six sessions per history contain three targets each. Other sessions have no acquisition denominator for this panel. For conditional retention use the same targets at two audited states and count prior positives as the denominator. Report missing intervals as unavailable. A source-session-to-endpoint comparison measures survival over varying horizons. Label that separately from adjacent-update retention.

## Reproduction and cost

Run from the experiment directory. With the released files present, run the check. To reconstruct the ten JSON files in a clean copy with the same inputs and `authored.txt`, use the freeze command. It refuses to overwrite existing files.

```sh
python3 ledger/freeze.py --check
# Clean copy only
python3 ledger/freeze.py --freeze
```

The exact source inspection and assembly commands are in `commands.txt`. `freeze.json` contains SHA-256 hashes of all ten input views, the two assembly scripts, the authored panel and all ten output ledgers. Its own digest is `a8a16e86d7969d5f2625511ca84945017243170eff71ed6c505238f877c2c237`.

Source selection and drafting used the existing Codex session and local Python. There were no separate inference endpoint calls or DGX jobs for this step. The Codex subagent's own inference usage and monetary cost are unmetered here. Local filesystem timestamps from initial frame script creation to ledger freeze span about 164 seconds. This is a preparation interval shared by all systems, excludes preliminary reading and documentation, and does not measure model latency. Offline judgments on frozen memories have separate costs.
