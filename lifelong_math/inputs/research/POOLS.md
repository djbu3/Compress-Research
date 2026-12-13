# How much can selection improve the saved candidate pools?

**On the same accepted candidates, the exact solver gained zero covered rows and saved zero tokens over greedy across all 355 valid evaluation updates.** The evidence supports improving proposal quality and verification before increasing solver effort. Different selections can still change future memory or answer quality.

## Reproduce the cache analysis

```sh
cd /home/seokjoo/locomo_discovery
python3 research/pools.py --cache ../locomo_compaction
```

[Python source](pools.py) uses the standard library to read the previous evaluation and matched replays, their JS parent traces, the saved exact-solver comparison and the previous verifier study. It creates [per-update statistics](pools_steps.csv), [totals](pools_totals.csv) and [verification results](pools_verification.csv). No new inference or optimization was run. All costs are from the previous traces.

## Seven evaluation conversations

Each track attempted 202 updates. Candidate construction failed on 35 capped and 14 preservation-first updates because an atom or turn was invalid. Those steps used source fallback and are included in cost totals only. Each new target below is a generated atom. An earlier memory line is a separate historical target at every step. Neither count measures distinct true facts.

| Greedy track | Valid steps | New targets | Two texts proposed | After screening | After audit | Two undominated texts | Steps with such a choice |
|---|---:|---:|---:|---:|---:|---:|---:|
| JG_B, 1,000 tokens | 167 | 2,790 | 1,558 | 751 | 53 | 28 | 15 |
| JG_F, preservation first | 188 | 3,186 | 2,005 | 755 | 261 | 174 | 71 |

A choice requires at least two distinct candidate text hashes for the same current target at that stage. A candidate is dominated if another covers at least its admitted targets at no greater token cost and improves at least one criterion. Requiring distinct cost or coverage after this test yields 28 and 173 targets, respectively. This is a local test. Capped selection can still choose between entirely different targets.

| Track | Initial merges | Passed signatures | Audited | Any credit | All requested edges | Selected with ≥2 edges |
|---|---:|---:|---:|---:|---:|---:|
| B | 630 | 343 | 314 | 237 | 80 | 95 |
| F | 669 | 305 | 287 | 242 | 95 | 121 |

A partial merge can retain several edges. In B, 602 fresh targets never appeared in an audited candidate, another 853 had no credited edge after checking and 427 lost out under the cap. The cap also displaced 421 historical targets. In F every new target was checked but 1,087 had no admitted edge. In 168 valid F steps source fallback supplemented the accepted selection. These are losses in the selection matrix, before any verbatim fallback. The verifier used at most two calls and 24 candidate checks per update.

The archived HiGHS comparisons reached a zero reported gap. B had 2,303 omissions among 10,254 current and historical rows, F had 1,087 among 47,766. Exact and greedy tied on row count and serialized selection cost at **every** step. Selected IDs differed at 102 B steps and one F step. Exact solves took a cumulative 3.82 and 15.57 seconds. This comparison freezes each final matrix and cannot estimate what a different shortlist, different verifier or new chronological run would achieve.

| Track | Joint input / output tokens | Audit calls | Audit input / output tokens | Joint request s | Audit request s | Median update s |
|---|---:|---:|---:|---:|---:|---:|
| B | 449,657 / 89,804 | 221 | 341,570 / 9,281 | 11,217.6 | 2,360.3 | 66.08 |
| F | 1,804,053 / 96,098 | 340 | 564,368 / 15,161 | 12,687.9 | 2,896.1 | 74.92 |

Request totals count each logical use including shared calls. Concurrency, queueing and reuse prevent interpreting these sums as elapsed campaign time or GPU-seconds.

## Nine matched capped development updates

The first three updates of conversations 26, 30 and 41 share JS parent memory, targets and initial proposals. The script checks those identities. The parent calls used 16,847 joint tokens in total. Replays reuse those calls. Additional generation targeted similarity (S2), the anchor's dual price (D2) or the group's price sum (C2). Verification changed between replays.

| Arm | Additional proposals selected / made | Extra generation tokens | Audit tokens | Missed / 243 | State tokens summed | Targets gained / lost vs JS | Shorter with identical covered IDs |
|---|---:|---:|---:|---:|---:|---:|---:|
| JS | 0 / 0 | 0 | 26,712 | 43 | 4,213 | 0 / 0 | 0 |
| JG | 0 / 0 | 0 | 26,711 | 43 | 4,209 | 1 / 1 | 0 |
| S2 | 5 / 18 | 4,762 | 27,661 | 44 | 4,301 | 7 / 8 | 0 |
| D2 | 8 / 18 | 4,341 | 27,766 | 43 | 4,120 | 7 / 7 | 1 |
| C2 | 5 / 18 | 4,873 | 27,819 | 45 | 4,122 | 10 / 12 | 0 |

D2 saved 93 summed state tokens at a cost of 5,395 extra generation and verification tokens. Only one update shortened with the same covered target IDs. All 43 JS omissions lacked an admitted edge. The nine exact JS selections and cached greedy solves on identical JS edges even chose the same IDs. The separate JG replay changed two edge matrices. The four-token replay difference cannot be attributed to the solver.

## Independent check of the old verifier

The previous blinded AI reviewer judged local source support and preservation. Of 173 proposals, 162 were determinate, including 109 judged invalid on at least one requirement. The archived [policy comparison](pools_verification.csv) shows 37 of 82 selected proposals lacked local source support under bounded checking (V3), versus 50 of 90 with exhaustive model checking (V0), 58 of 91 with flat signatures (V1) and 79 of 127 with structured signatures (V2). V3 used 16 calls and 26,712 tokens versus V0's 25 and 36,491. A wrong source pointer or incomplete evidence window can fail this test even for a true statement. The small sample and single AI reviewer limit generalization. Improving local support and the availability of useful merges is the clearest follow-up hypothesis.
