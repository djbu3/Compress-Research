# Blind endpoint audit by reviewer A

One Codex subagent assessed conv-42, conv-43 and conv-44. This reviewer also authored the fixed source panel before seeing candidate memories. These are model judgments from the assistant, with no second independent adjudication. The reviewer used assigned public packets, the protocol and the anonymous line index. No benchmark QA, raw runs, solver traces, private keys, other reviewers' judgments or expanded scores were consulted. Length and style can reveal likely method families. Blinding was procedural in a shared workspace.

The packet became ready at 11:29:59 KST on December 13, 2026. Elapsed time from starting the review at 11:30:05 through final validation at 11:33:11 was about 186 seconds. Retention judgments were frozen by 11:31:41 before source excerpts were opened for the reverse audit. These durations exclude prior setup, waiting for the packet and writing this note. The offline audit scripts did not use the model server. Internal assistant token and billing information was unavailable.

Each anonymous state was checked against its eligible prefix of 15 or 18 targets. The index aligns exact lines shared by multiple anonymous states. In some views repeated dates and state columns were hidden to save space. Required dates for positives were checked on the original lines. The retention script maps each manually selected line index back to actual one-based memory line numbers. It checks for state membership of each cited passage. All three forms passed blind.py check. The coordinator handles score expansion.

| Conversation | Unique states | E | P | A | C | Claims S | N | U |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| conv-42 | 7 | 46 | 55 | 19 | 0 | 17 | 2 | 0 |
| conv-43 | 7 | 35 | 57 | 28 | 0 | 17 | 1 | 0 |
| conv-44 | 9 | 49 | 72 | 27 | 2 | 15 | 1 | 2 |

These are counts before expansion to trajectories. P includes broad topical overlap without full recoverability and can be subjective. Only E is counted as fully retained. No references were edited or excluded.

## Decisions worth checking

- In conv-42 s01, the implicit subject of finishing a second screenplay with mixed hope and doubt was resolved from the text about Joanna's screenplays on the same line. The more ambiguous isolated clause about joining a group was insufficient for full credit. For target 18 in s04 and s07, praise or love for a script alone left the direct communication from the actor to Joanna unclear.
- In conv-43, sharing a photograph alone does not establish who took it. For target 7 in s01 and s04, Tim explicitly says he snapped it. For target 13 in s05 and s07, the report of sharing a photo from a morning workout was partial. Target 15 accepts a small get-together with wife and family to celebrate the milestone. The wording does not require sole hosting.
- In conv-44, an anticipated hiking outing with one's dog counts as a trip for target 2. An apartment preference alone does not establish current residence. In s07 and s08, the phrase "his girlfriend Toby" conflates two companions at the camping event in target 7. In s02 target 16 a past-tense report of a visit "on Friday" on Wednesday, November 22, was interpreted as the preceding Friday. In s07 target 18, a future leashing plan was partial for ongoing practice.

## Reverse audit

Each sampled line contributed only its first checkable assertion. Statements reporting an act of asking or advising were judged as such. Explicit reactions were eligible even when followed by a question. Report headers anchor the conversation date. A specific date embedded in an event claim needs separate support. Examples include conv-43 q05, where a signing report became an exact signing date, and conv-44 q16, where June 13 could attach to sharing or climbing. Dates and modalities are sensitive to interpretation. The source excerpts and nearby context were searched by date, turn, names and wording. The reviewer could not verify every later clause or reconstruct unspecified photographic details. The audit is a small first-assertion sample. A multiline summary and a single short passage can each contribute only a few assertions even when their total factual content differs greatly.

The command log contains the review and replay commands, including manual judgment scripts. Replaying them recreates existing decisions. This does not supply an independent repeat review.

```text
80281d6ee17cbffc4b13e24010c6eac182b80e8995fa27e377df30452cb58cc9  blind/eval/reviewer_A/retention-42.json
4f63e4a982524b192b61533b897c785b98730689e550bd8a10e22fcf4c1dc8b9  blind/eval/reviewer_A/retention-43.json
57b59e7b9f657b77c61cafc48a63927fd94bbbf08483a713e5dc050f345f5960  blind/eval/reviewer_A/retention-44.json
ec87e395f6b08d7ad0d6a5fc134e6e828f0882a4496e9120ac1b3e9f132dfa9e  blind/eval/labels/conv-42.json
f681d6a1778bc2d10c689ab004c054e900f03272c50e550a255b9ea192a79c3e  blind/eval/labels/conv-43.json
7ac055d1c3243196fa0f21d26627c29f36b9bed1e20bc9fcc548f78deac3d6cf  blind/eval/labels/conv-44.json
```
