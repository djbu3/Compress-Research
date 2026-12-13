# Independent replay of synthetic scores

Run `./run checks/audit.py` in the study directory. The replay passed in 17.752 seconds inside the audit function, excluding interpreter startup. It uses saved predictions. No models were loaded or fitted. This is an automated check by a separate AI agent.

|Scope|Verified count|
|---|---:|
|Held-out synthetic result files|120|
|Structured method × history observations|768|
|Raw method × history observations|168|
|Structured session updates|4,608|
|Query traces|39,312|
|Reversed-order queries with a nonempty budget interval|18,720|
|Successful containment prefixes with independent token recount|21,206|
|Paired lexical substitution checks|2,688|
|Paired alias checks|672|

The unit counts include repeated fits, controls and perturbations of eight histories. The independent sample size stays at eight histories.

## How the replay works

1. Regenerate each world with the original generator and use the original literal schema conversion for copy policies. Verify every target by a direct linear scan of dated signed facts. Repeated facts do not grant extra credit.
2. Independently accumulate each writer's frozen tuples in order. Check all six session summaries, positions of timestamps, recall, precision, extraction accuracy, mean prefix recall, compressed byte sizes, token counts and final serialization. Rebuild raw text with dated lines and verify each ranking is a permutation of all 90 positions.
3. Execute each predicted program against the decoded memory by scanning the list at each hop. Select the newest qualifying edge with insertion order breaking ties. Check the oracle-query and oracle-graph interventions and the saved prefix of each route. Eight predicted paths exceeded the three-edge logged preview. Reconstructing the full paths gave zero discrepancies in the diagnostic that ignores relation names.
4. Check each committed route or raw ordered prefix, the first edge, full storage coverage, coverage at 48, 80 and 128 tokens, and exact success in both orders. Recompute the minimum cost of either path and their union using the cheapest record per fact. Verify both individual paths fit strictly below the union cost. In every case with complete support, retokenizing the joined prefix gave exactly the charged sum of individual record costs. These checks apply to the study's line delimiters and tokenizer.
5. For both masked decoders across four fits compare the unseen ordinary names with their invented replacements. After consistent relabeling, stored state, parsed requests, target paths, returned previews, storage coverage and exact decisions all agree. At the primary fit, unrelated question aliases leave the stored state and targets unchanged. Predictions of the query program change only by the expected lexical substitution for the copier and remain fixed for the closed decoder.

## What remains unverified

The audit shares the generator, schema conversion and tokenizer. It cannot independently establish that every surface string expresses its intended fact. It checks serialization from the saved tuples and scoring from saved programs and ranks. It does not reproduce neural inference, measure causal generalization, establish freedom from data leakage, or audit auxiliary development and counterfactual probes. The raw method receives credit for a prefix of reference length. The structured methods must commit to the complete path. The natural-language direction test has its own [audit](NATURAL.md).
