# Retrieval support panel A

One Codex subagent wrote the factual premises for all 660 QA rows in conversations 42, 43 and 44, in that order. The only study records opened for this task were the corresponding offline question files and input dialogues. The reviewer had earlier judged anonymized endpoint memories from these histories in a different experiment. The reviewer did not consult those packets again, any retrieval results or model predictions during construction. The panel is therefore procedurally separated from retrieval outputs but has prior exposure to the conversations. No external calls, inference service or accelerator calls were used. The assistant's own inference usage was unavailable.

On December 13, 2026, local +09 time, this task began at 12:25:31. Conversation 42 was ready at 12:30:13, 43 at 12:33:04 and 44 at 12:35:11. Total elapsed time to last release was 580 seconds. The command log includes the manually authored lines. The validation checks sequence and completeness, category 5 coverage, source ID existence and basic format. Semantic decisions were made by the reviewer.

| History | QA rows | Eligible | Foils | Excluded | Multiple paths | Atom occurrences |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 260 | 175 | 61 | 24 | 13 | 312 |
| 43 | 242 | 153 | 64 | 25 | 19 | 260 |
| 44 | 158 | 108 | 35 | 15 | 25 | 207 |

The aim is to recover the dialogue premises needed to answer. Open inference references cover personal context, leaving external knowledge or speculation outside the atom. The geographical, medical and entertainment questions illustrate this distinction. For example, 42 q12 codes reported allergies only. The references do not establish a diagnosis, the safety of a pet, or a particular game console. Tickets requiring unseen photo details, an unavailable title, an unsupported date or participant substitution are marked X with an explanation. Multi-part references requiring a missing answer component are generally excluded in full. A missing adjective can be incidental when the underlying event and requested detail are individually clear. For example, 42 q15 asks for the date of the single reported hair dye event. The hue is unknown and 42 q16 and q89 requiring it are excluded.

A report date anchors relative language. Several questions paraphrase a plan as an event. Where the requested detail can be supported by a dated plan, the atom states the plan and does not certify completion. For example, 42 q25 and 44 q22 use plans. Compound counts reflect distinct reported episodes or approximate date intervals. Counts cannot generally prove that no other events occurred. For 42 q68 a planned hike is retained as a premise for the benchmark's inference. For 44 q41 the latest named dog breeds are used despite conflicting earlier unassigned breeds. For 44 q45 the last November roster is used as the premise for a December projection. For 43 q18 book titles can stand as premises for authorship inference. Repaired missing or malformed upstream citations refer directly to valid turns.

Alternative paths are examples of sufficient dialogue premises. They are not exhaustive. A single source atom can contain a conventional phrase, named set or a conjunction closely tied to one event. The path count and retrieval score can depend on this granularity. Category 5 propositions mirror the altered questions and supplied foils. They may overlap with true statements, including 42 q236 about Joanna watching Little Women. They are diagnostic controls and provide no independent ground truth about falsity. No QA responses were generated here.

```text
9993b30d164ada8c8023c005142c7e8de9e9374a100c474ef446c1450cefc015  conv-42.txt
cd3d600b2af3f0c17cd49c03af9ee0a4a56cc6b2db5eb5b3b63c890f6da9ac29  conv-43.txt
8b65559a1fb5d646d4a769d6884dd55e69aa708b2e19e040f965514f538183c6  conv-44.txt
```
