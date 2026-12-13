# Controlled graph training stream

This directory is a synthetic source generator. It contains no conversational benchmark inputs or answer targets. No model call is needed to build the source data. The model under study must receive the ordinary dialogue, with graph fields stripped before any writer call. Subsequent semantic assessment compares the outputs with the target propositions.

## Population and split

Each history joins two recurring speakers to six projects, three per speaker. A project has an associated helper and that person's relationship to the speaker. Over three sessions the speaker reports three different event types for each project. A dated meeting, gift, accompanied visit, unusual badge, denied signup, undecided intention, corrected room or attributed grant rumor is drawn first. The source generator also creates a visit location per project and a transport mode for two of the six visits per session. Input and proposition templates render the same sampled values. Only properties actually expressed in dialogue are labeled. For example, a sampled helper with a role contributes a stated role only when the relation template is drawn.

| File | Histories | Sessions | Dialogue turns | Target turns | Target propositions |
|---|---:|---:|---:|---:|---:|
| seed.json | 36 | 108 | 2,592 | 1,512 | 1,674 |
| control.json | 18 | 54 | 1,296 | 756 | 832 |
| transfer.json | 18 | 54 | 1,296 | 756 | 833 |
| adaptive.json, created from supplied errors | 18 | 54 | 1,296 | 756 | depends on sampled types |

These counts follow [the source checks](checks.json). The control represents another unweighted draw from the initial generator. It is a counterfactual extension alongside the adaptive extension. The transfer split holds out every speaker and helper name, project, named town and primary wording family. It retains the graph structure, broad category set, English language and short reaction phrases. It tests limited synthetic transfer. Actual conversational transfer requires a separate evaluation.

## Data contract

The main files contain a list of records with a unique session ID, a one-based session number, report date, speaker-tagged turns and canonical facts. The history identifier is the session ID up through the penultimate dash-separated field. Facts have a zero-based turn, a kind and a complete target sentence. A correction contributes two propositions, one for the actual room and one for the error. A relation contributes two, one for accompaniment and one for the social tie. For other primary types we preserve the qualifiers together with the claim. In particular, an affirmative signup, certain promise or actual grant cannot establish the intended negative, undecided or attributed proposition.

Each companion file named with the suffix _edges.json records graph nodes, their zero-based source turn indices and which turns contain no target. Unexpressed graph properties are internal random draws. They cannot support an assertion. Each node's turn sequence contains a primary statement, then a location and sometimes a travel follow-up. The turn field locates the detail and does not certify that the turn by itself entails the full proposition. A reply such as “I took the bus” requires a preceding place and project to preserve an attributed journey. The full event can be inspected with the companion node. Questions and short responses are outside the target set. A negative label on those turns means only absence of a targeted statement.

## Adaptive draw

Initial histories use Python Random seeds 1337 through 1372. Control and adaptive use 3887 through 3904. Transfer uses 5238 through 5255. Per project and per primary type k, independently draw U in [0,1). Sort types by ascending −log(1−U) / (0.10 + error[k]) and use the first three, in order. This exponential race gives a weighted sample without replacement. The positive floor keeps support for every primary type. The eight primary type names are date, quantity, relation, rare, negation, intent, correction and attribution. Auxiliary place and travel frequencies are fixed to keep the dialogue structure stable.

Use only pre-transfer training errors. The adaptive draw holds speaker assignments, projects, role draws, session schedule, item values and source target-turn counts fixed relative to its unweighted control. Templates and locally responsive text can change with the event type. Uniform weights regenerate the control's dialogue and facts exactly. Matching on sessions and turns does not guarantee identical tokens, fact counts, output lengths or verification workload. Always report measured costs separately. The comparison probes one adaptation step. A positive result would require additional rounds and out-of-generator checks before claiming ongoing self-improvement.

## Reproduction

Use Python 3 with the standard library and an English month-name locale. Commands are relative to the study root. Run generator commands on a working copy to preserve the frozen data.

~~~bash
python3 graph/seed.py
(cd graph && sha256sum -c FIXED.sha256)
python3 -B graph/check.py > graph/checks.json
~~~

For an adaptive draw, supply a JSON object containing all eight named rates in [0,1]. A history always uses three distinct types per project. Additional keys for the two auxiliary outcomes are ignored by the sampler.

~~~bash
python3 graph/seed.py --adaptive "$ERROR_JSON"
python3 -B graph/check.py > graph/checks.json
~~~

The original generation used the first command from within graph as python3 seed.py. Before staging the transfer input we corrected an article in 14 rare-attribute turns and regenerated the lock. The original fixed seed and control files passed their existing checksums unchanged. The final [hashes](FIXED.sha256) cover the generator and all six fixed data files. The [test script](check.py) checks deterministic regeneration, chronology, project continuity, disjoint transfer entities, field values against both strings, basic polarity and modality markers, source indices, paired counterfactual alignment, and a flat and a concentrated error input in memory. These are source-level consistency checks. They cannot verify the memory writer's output.

## Scope and limitations

The conversations are controlled English roleplay. Six updates in every session and a regular alternation of speakers permit shortcuts from position or recurrent templates. The location and transport targets account for more than half of all seed propositions. Per-type breakdowns and controls using only length, position or lexical features can expose this imbalance. Project location may vary between visits. A room correction resolves two numbers within one turn. It does not test cross-session belief revision. Some information is repeated across sessions but each event is reported at a specific time. Within one history an old visit remains evidence for that visit only. Pronouns, attributions and modal force require semantic judgment. Transferred wording can change difficulty even for the same category. Synthetic improvements must be separated from improvements on natural dialogue.
