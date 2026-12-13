# Blinded evaluation packets

Use these utilities after the designated state files are frozen. They only read persisted state and the independent source panel. They do not import the constructor, open benchmark QA files or call the inference server.

## Coordinator

Run from the study directory. Example commands follow. Replace folders and arms with the actual completed chain names, including only complete trajectories within each panel. The default pair of tracks is B and F. A comma-separated list in `--convs` selects a subset. For a folder named `runs/primary` the default output path is `blind/primary`. Give `--out` a new path for an additional independent panel.

```sh
python3 ledger/freeze.py --check
python3 -m unittest -v test_blind
python3 blind.py make pilot pilot --arms B1,B2,JS,C2
python3 blind.py make dev dev --arms B1,JS --convs conv-41
python3 blind.py make eval eval --arms B1,JS
```

The pilot uses sessions 1, 2 and 3 of conv-41 with the pilot reference panel. The full development and comparison panels use the penultimate and final sessions of each designated conversation, with the 18-target source panels. The builder checks chain continuity, shuffles states using a fixed SHA-256 order and assigns anonymous state IDs. Byte-identical memories in the same conversation receive one judgment. The same memory across horizons is judged against the union of then-eligible targets. Expansion truncates to the correct prefix for each use. No arm name, solver data or online judgment goes to the public packet. Record formatting, length or content may suggest an arm. Blinding cannot rule out style recognition.

Give each reviewer only the assigned conversation's `public/` files and `labels/` form. Save the methods key separately in `private/`. Do not give reviewers the chain files, QA material or online judgments. Reviewers must avoid looking at `private/` or scored files. This separation is procedural if reviewers share the filesystem. Keep method-generated outputs out of target selection.

## Reviewer, phase one

Read the frozen target list, then each numbered state. These commands render compact views of the packets.

```sh
python3 blind.py show blind/pilot conv-41 targets
python3 blind.py show blind/pilot conv-41 s01,s02
python3 blind.py show blind/pilot conv-41 all
```

For each state, judge only the first **n** targets specified by the display. Evaluate the complete memory in isolation. Ignore apparent method identity, source dialogue, QA, online judgments and other states. Never repair a missing premise with facts learned elsewhere. A claim requiring a relative time needs its anchor or a corresponding absolute time. Treat leading record dates as report dates unless marked otherwise. The original date alone does not imply the event happened that day. Distinguish plans from completions, wishes from commitments and history from current states. Preserve the direction of attribution and all required qualifiers.

Edit `blind/pilot/labels/conv-41.json` or the corresponding assigned path. Under `states` enter one character per target in order. Spaces are ignored. Under `spans` enter the one-based memory line number for each E in order. Use a quoted value like `"2+4"` when more than one line is needed. Each positive judgment needs evidence. A zero-positive state has an empty span list. The labels mean

| Code | Decision |
|---|---|
| E | Fully entailed by stored wording, including faithful paraphrases |
| P | Topically relevant but missing at least one required part |
| C | Incompatible assertion about the same fact and time |
| A | Absent |
| U | Ambiguous, conflicting or otherwise indeterminate |

Only E counts as retained. Do not count a topic match as recovery of the full relationship. Write any apparent reference issue to a separate note keyed by conversation, target and state. Keep the original label, denominator and target text. Do not query a second reviewer to obtain a more favorable label.

## Reviewer, phase two

Finish and save memory retention labels before opening source excerpts. The reverse audit asks whether sampled output claims have support **anywhere in the conversation through the endpoint**. The pilot stops at session 3. Restrict searches to the supplied source view. These helper commands show the sampled records and search source text, names and dialogue IDs.

```sh
python3 blind.py show blind/pilot conv-41 claims
python3 blind.py sources blind/pilot conv-41 'yoga|aerial|D1:3$'
python3 blind.py sources blind/pilot conv-41 '^D1:(2|3|4) '
```

For each sampled record, select the **first independently testable assertion** in reading order. Include its speaker, date, modifiers and uncertainty. Skip standalone headers, greetings and questions. Preserve explicit emotive claims or preferences. In a first-person verbatim turn use the retained speaker. Read any required context before judging. Search synonyms, related turns and dates, including context before and after plausible hits. A failed keyword search alone cannot establish absence. When exhaustive review is infeasible or ambiguous, use U.

Under `claims`, enter one four-element JSON array per q-ID. The fields are decision code, the exact assertion in clear prose, source IDs separated by commas, and a brief justification. Source IDs are mandatory for S. An empty source string is acceptable if no supporting text is found. Start each reason with a primary type where possible, using `time`, `modality`, `negation`, `quantity`, `attribution`, `other` or `none`. Keep uncertainty separate from errors.

| Code | Decision |
|---|---|
| S | Source history supports the full claim |
| N | Source contradicts it, or full review establishes a substantive unsupported addition |
| U | Ambiguous or insufficiently checked |
| X | No independently testable assertion on the sampled line |

A miniature format example uses invented lines and labels solely to illustrate the data structure.

```json
{
  "states": {"s01": "EPCAE", "s02": "AUAAP"},
  "spans": {"s01": [3, "2+7"], "s02": []},
  "claims": {
    "q01": ["S", "Ari enjoyed the recital.", "D1:3,D1:4", "none, Ari explicitly said so."],
    "q02": ["N", "Ari performed in June.", "D2:7", "time, the source specifies July."]
  }
}
```

Check each completed conversation before notifying the coordinator. A validation error concerns formatting or missing entries. Do not change a properly recorded semantic decision based on any subsequent method comparison.

```sh
python3 blind.py check blind/pilot conv-41
```

## Coordinator after annotation

```sh
python3 blind.py score blind/pilot
```

Score once after all conversations in a packet have labels. The script writes `fact_audit.csv` and `claim_audit.csv` alongside the packet folders. It refuses to overwrite existing scored files. Preserve original labels and their file hashes. For an independent second review, duplicate the unopened packet before either reviewer supplies labels, then retain both streams and report disagreements.

* Retention uses the share of E among all eligible targets. At each audited state, `new=1` marks source-session targets. For adjacent audited updates, restrict to `prior_positive=1` for conditional retention. A blank prior label means the immediately prior state was unavailable or the target was new. Report zero denominator as NA. For full chains, only the last update has an audited predecessor. The penultimate update may have no acquisition targets.
* Output factuality samples at most four distinct nonblank endpoint records. For each line use the earliest session in which that exact line appeared in persisted states, including punctuation. For duplicate endpoint states take the earliest appearance across matching trajectories. Bin into chronological thirds using the source ledger cutoffs. Sample one record per occupied third before filling remaining slots, in fixed SHA-256 order with seed 17. A full rewrite may leave only late records by this rule. This stratifies **persisted wording age**, which may differ from the age of the underlying event. Report occupied strata. Identical sampled lines within one conversation share a judgment. Expanded rows assign that judgment to each corresponding method. Four per endpoint is a small diagnostic sample, biased toward the first assertion per line. Its result cannot establish whole-memory factuality.
* Report unsupported claims as N/(S+N), with U and X independently counted. A conservative sensitivity is (N+U)/(S+N+U). Disclose exact denominators. The two directions, source target retention and output claim support, have different samples.
* Constructor, QA and online verification costs are separate from these offline reviews. Record reviewer identities, elapsed preparation and review intervals, available model usage and any inaccessible usage. The packet scripts alone make no inference calls.
