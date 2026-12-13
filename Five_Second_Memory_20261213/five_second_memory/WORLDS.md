# Observable histories and independently generated questions

The generator in [world.py](world.py) models a personal network of ten people. It creates observations first. A separate pseudorandom stream chooses questions only after the history exists. The two streams use distinct seed prefixes. Replacing the question sampler leaves session content and order unchanged. An AI agent wrote and checked the stream. It has no independent human validation.

## Contract

`world.make(seed, family)` returns a list of sessions and a separate list of assessment tuples. Every input observation is a five-string tuple in subject, relation, object, report date and status order. The public grammar maps one such tuple to one stand-alone natural-language sentence with `world.render(fact)`. The reverse mapping `world.parse(sentence)` needs just that sentence and the grammar. It has no access to person lists, history, question, generation seed, graph, or reference facts. Generated statements use only letters, spaces and ISO dates within their corresponding fields.

A typical observed statement is “On 2025-03-14, Mira named Liam as a mentor.” This is an illustration. A query might ask which club the mentor named by Mira joined. A valid answer requires both the directed nomination and a separate club statement by Liam. A club record without the nomination cannot identify its relevance to Mira. Nominating someone as a mentor or project partner implies no reciprocal nomination. There are no inferred edges between people simply because they have the same attribute.

Each session contains a day's new observations, shuffled together with occasional re-quotations of earlier statements. Dates denote the original report date and remain unchanged on re-quotation. A new session can therefore contain more than one report date. Unseen nomination edges, graph topology rules and values that might have been sampled never count toward evidence. Scores use only propositions actually asserted.

| Component per trajectory | Count | Design |
|---|---:|---|
| Sessions | 12 | Independent random gaps of 1–8 days between reports |
| People | 10 | Each one is an anchor, and may also be a bridge or a distractor |
| Stable primary facts | 80 | Two directed nominations, club, ingredient avoided, leisure pursuit, pet name, travel mode and a counted contribution per person |
| Dated states | 30 | Three distinct bases on three days per person |
| Visit statements | 30 | One destination each for a possible, ruled-out and actual visit per person |
| Further dated confirmations | 6 | Stable facts repeated on a later date, providing alternative support |
| Exact re-quotations | 12 | Repeated assertion with the original date |
| Total observations | 158 | 146 unique signed and dated tuples |
| Questions | 40 | Ten per stratum and one of each stratum per person |

Question tuples contain question text, stratum, sufficient paths and a reference answer. Only the original text can go to a ranker. A sufficient path is a conjunction of exact statements. Every alternative path is independently sufficient. Stable nominations, club membership, preferences and pet names can be witnessed by equivalent reports on different dates. Taking a Cartesian product of those witnesses gives all corresponding paths. A temporal question instead requires each named day's state. A path with the roles reversed, the wrong date or an incompatible modality cannot pass by string overlap. Repeating a true statement does not create new evidence. The graph treats a reported possibility as a fact about uncertainty. It gives no credit for asserting that an uncertain visit took place.

## Demand types

- **one** asks for one object, sometimes including a quantity or a visit status.
- **multi** follows one nomination for five questions and two directed nominations for five others before asking for another person's attribute. The nested roles can differ, so reversing their order can lead to a different person. There are no loops back to the original anchor in a required path.
- **time** asks for bases on two named dates in chronological order. Half the questions additionally require a nomination to reach the relevant person. The output scoring target is both premises (plus any bridge). It does not evaluate whether a reader doing QA subsequently orders the answer correctly.
- **open** asks which personal information matters for a picnic, gift, pet accessory or backup commute. Six or seven out of ten require a nomination. The tests concern retrieving one person's stated premise for a practical decision. They do not evaluate general world knowledge, answering quality, or the correctness of a recommendation.

## Family and language controls

Town uses two distinct nomination cycles. Harbor has local mentoring circles with cross-community project choices. Two structurally distinct families are reserved for the gated final invocation. They include concentrated mentorship and hierarchical roles, disjoint name and place pools, and changed query wording. All families share the public fact grammar and personal-attribute vocabulary. Topology, lexicon and question phrasing shift together in the final split. The results on that split cannot attribute changes to any one of those factors in isolation. The independent random unit is the full history, not a paraphrase or a question.

The optional development-only function `world.rephrase(question, seed)` substitutes task language, role synonyms and occasionally possessive nesting with the same directed meaning. It preserves the anchor name, requested quantities, ISO date sequence and reference paths. A fixed hand parser is an appropriate high bar for a known grammar. It does not measure general semantic understanding. The code is local and inspectable, so split control relies on the procedure in [PROTOCOL.md](PROTOCOL.md) and the final runner. This is a designed family split rather than a third-party blind benchmark.

## Validation log

The budget for each single-thread development check was seven seconds with an expected cost below one CPU second. There was no model inference. The command was run from this directory.

~~~bash
timeout 7 python3 -B world_test.py
~~~

The initial script passed in 0.053 s of internal elapsed time on ten histories. The paraphrase checks passed in 0.0741 s. An inspection then identified a syntactic ambiguity from mixing a possessive and a “picked by” fragment within the same role chain. Selecting one syntax for the entire chain removed that ambiguity before using this diagnostic. The complete check passed again in 0.0788 s on the same ten histories. It checks determinism, counts, signed-tuple round trips, date chronology, absence of directly supplied answers, direction, all alternatives, distinct state dates, and stable names and dates under paraphrase. The ten histories yielded 194 of 200 multi-hop and temporal items whose every valid path spanned more than one report date. Dates on re-quoted statements can differ from the session in which a quote appears. No held-out family was instantiated during generator debugging.

The generator does not model arbitrary free-text extraction, contradictory accounts of one event, implicit pronouns, or changes at unreported times. It also omits real co-occurrence statistics. These limitations matter when interpreting any synthetic gain.
