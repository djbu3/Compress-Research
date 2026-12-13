# Measured results

**Best practical choice for these short dialogues** — use the reversible archive and rerank the 32 most relevant overlapping pairs found by BM25. Complete support at 256 tokens rose from 32.42% to 63.08% using the same underlying turns. The full evidence ceiling stayed at 99.54%. [Deployable code](src/serve.py) reads just 26,882 bytes per history on average in the optional compressed format. The strongest selective method reached 64.08%, too small a lead to establish an advantage over the simpler method. LongMemEval favors singleton retrieval at 256.

[Interactive frontier](FRONTIER.html) · [Downloadable grid](tables/report/systems.csv) · [All counts](tables/report/scores.csv) · [Examples](CASES.md) · [Protocol and audit](EXPERIMENTS.md) · [Decision](FINDING.md)

## Reading the numbers

There are 1,001 eligible positive questions across seven previously examined histories and 202 updates. Rates below are percentages averaged equally over histories. All cuts require a complete sufficient route free of explicit conflict. Full denotes the entire text. @ columns count unique delivered passages. Numeric columns use a hard retrieved-token limit after reinstating report dates, attribution and newlines. Storage limits are separate. The complete grid has 1,120 combinations of state and retrieval configuration, including controls and some equivalent recipes. It is an exploratory grid on shared data.

Bytes count UTF-8 plus persistent search keys including scales. Group boundaries, token counts and BM25 postings are derived from memory on load. No stored offsets. Earlier archives used explicit offset metadata. See the lossless format comparison below for a separately measured physical layout. Mini is the fixed MiniLM cosine baseline. CE means cross-encoder, with the candidate count in the name. Details and adaptation limits are in [Baselines](BASELINES.md).

## Same original MiniLM search

Raw here uses factored report dates. The previous unfactored stream had 24,382 tokens. Decoded records are identical. New sessions follow the same information boundary.

| State | Search | Text tokens | Bytes | Full | @1 | @3 | @5 | @10 | @20 | 128 | 256 | 512 | 1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B1p_B | mini | 813 | 15,245 | 9.88 | 3.53 | 4.91 | 6.42 | 8.10 | 9.88 | 4.37 | 5.99 | 7.66 | 9.72 |
| B1_B | mini | 998 | 27,152 | 9.03 | 4.69 | 6.46 | 7.45 | 8.53 | 9.03 | 6.81 | 8.01 | 8.92 | 9.03 |
| JG_B | mini | 987 | 44,770 | 3.08 | 1.93 | 2.90 | 2.90 | 2.90 | 2.99 | 2.90 | 2.90 | 3.08 | 3.08 |
| B1_F | mini | 6,912 | 164,405 | 53.51 | 25.29 | 34.32 | 38.27 | 42.70 | 46.18 | 32.99 | 38.57 | 42.99 | 46.57 |
| JG_F | mini | 14,071 | 415,065 | 63.66 | 15.64 | 23.10 | 27.73 | 33.50 | 39.36 | 25.37 | 31.78 | 37.79 | 43.81 |
| event_all | mini | 5,711 | 322,077 | 64.98 | 19.89 | 32.70 | 37.58 | 43.32 | 49.76 | 37.64 | 43.95 | 50.16 | 54.69 |
| atom_all | mini | 10,495 | 718,903 | 80.14 | 16.78 | 31.67 | 37.86 | 45.12 | 51.69 | 39.21 | 47.03 | 53.69 | 60.49 |
| raw_all | mini | 19,217 | 570,328 | 99.54 | 14.25 | 24.36 | 31.00 | 39.12 | 50.54 | 22.52 | 32.42 | 43.18 | 54.22 |


## Same retrieval upgrade across writers

Each state gets dense retrieval of the top 96 adjacent pairs, cross-encoder scoring and deduplication. The next group uses the same lexical top 32 with no vector keys. Adjacency in generated lists describes stored order within a visible date. It does not certify an actual exchange.

| State | Search | Text tokens | Bytes | Full | @1 | @3 | @5 | @10 | @20 | 128 | 256 | 512 | 1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B1_F | pair96 | 6,912 | 143,120 | 53.51 | 31.01 | 40.35 | 42.96 | 46.92 | 50.40 | 38.48 | 43.55 | 47.47 | 50.53 |
| JG_F | pair96 | 14,071 | 392,903 | 63.66 | 21.15 | 33.71 | 39.49 | 44.66 | 48.86 | 36.21 | 43.43 | 47.74 | 50.95 |
| event_all | pair96 | 5,711 | 299,914 | 64.98 | 26.12 | 41.68 | 46.76 | 51.60 | 55.46 | 46.93 | 51.76 | 55.81 | 58.36 |
| atom_all | pair96 | 10,495 | 696,741 | 80.14 | 23.76 | 42.14 | 50.76 | 58.39 | 64.32 | 52.19 | 60.28 | 65.20 | 69.13 |
| raw_all | pair96 | 19,217 | 548,166 | 99.54 | 26.20 | 50.78 | 60.51 | 69.63 | 74.42 | 47.10 | 63.49 | 71.29 | 75.68 |
| B1_F | lexpair32 | 6,912 | 31,102 | 53.51 | 30.71 | 39.45 | 41.84 | 44.22 | 45.41 | 37.78 | 42.07 | 44.42 | 45.52 |
| JG_F | lexpair32 | 14,071 | 54,983 | 63.66 | 20.95 | 33.24 | 38.27 | 42.78 | 46.86 | 35.13 | 41.66 | 45.71 | 47.88 |
| event_all | lexpair32 | 5,711 | 28,042 | 64.98 | 25.50 | 40.40 | 43.97 | 46.78 | 49.09 | 44.16 | 47.28 | 49.36 | 50.64 |
| atom_all | lexpair32 | 10,495 | 51,511 | 80.14 | 22.80 | 40.56 | 48.50 | 53.41 | 57.55 | 49.56 | 54.59 | 58.28 | 59.15 |
| raw_all | lexpair32 | 19,217 | 82,648 | 99.54 | 28.31 | 51.73 | 60.89 | 69.87 | 73.40 | 48.46 | 63.08 | 71.15 | 74.19 |


## What changes the ranking of the same raw turns?

The difference between 32 hybrid singletons and the proposed lift also includes extra scores. Compare against both 96-score controls. The chunk-based baseline overtakes the lexical pair recipe at 1,000. Models and methods have [different costs](tables/report/live.csv).

| State | Search | Text tokens | Bytes | Full | @1 | @3 | @5 | @10 | @20 | 128 | 256 | 512 | 1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| raw_all | random17 | 19,217 | 82,648 | 99.54 | 0.09 | 0.37 | 0.53 | 1.05 | 3.41 | 0.37 | 0.53 | 1.43 | 4.05 |
| raw_all | bm25 | 19,217 | 82,648 | 99.54 | 21.67 | 34.96 | 40.32 | 47.28 | 54.48 | 32.41 | 41.84 | 49.09 | 56.46 |
| raw_all | bm_pair | 19,217 | 82,648 | 99.54 | 16.71 | 41.76 | 50.60 | 58.78 | 66.00 | 38.63 | 52.44 | 61.54 | 67.80 |
| raw_all | mini_rrf | 19,217 | 570,328 | 99.54 | 20.96 | 35.92 | 43.32 | 52.59 | 61.84 | 31.35 | 45.20 | 55.40 | 64.94 |
| raw_all | mini_mf | 19,217 | 570,328 | 99.54 | 24.92 | 33.29 | 43.20 | 54.54 | 62.00 | 31.32 | 46.19 | 56.58 | 64.93 |
| raw_all | mini_pair | 19,217 | 548,166 | 99.54 | 11.03 | 27.40 | 34.43 | 43.86 | 54.59 | 22.50 | 35.32 | 46.69 | 58.02 |
| raw_all | mini_dycp | 19,217 | 332,358 | 99.54 | 0.39 | 1.89 | 3.63 | 7.55 | 15.34 | 1.75 | 4.89 | 10.90 | 19.35 |
| raw_all | late_inner | 19,217 | 570,328 | 99.54 | 22.99 | 40.04 | 47.64 | 55.55 | 61.46 | 37.51 | 49.36 | 56.99 | 64.84 |
| raw_all | e5 | 19,217 | 570,328 | 99.54 | 25.88 | 41.95 | 47.31 | 56.21 | 63.21 | 38.33 | 48.47 | 58.82 | 65.59 |
| raw_all | e5_hy | 19,217 | 570,328 | 99.54 | 26.70 | 41.81 | 47.61 | 56.46 | 64.39 | 39.28 | 48.98 | 58.96 | 66.14 |
| raw_all | e5_spread | 19,217 | 570,328 | 99.54 | 25.85 | 47.47 | 56.63 | 65.70 | 71.40 | 42.63 | 57.74 | 67.35 | 73.12 |
| raw_all | e5_joint_hy | 19,217 | 1,035,846 | 99.54 | 28.83 | 48.56 | 57.37 | 66.98 | 74.58 | 44.75 | 59.25 | 68.65 | 76.12 |
| raw_all | rawrag_anchor | 19,217 | 166,470 | 99.54 | 2.05 | 10.02 | 19.27 | 33.32 | 46.15 | 8.57 | 23.19 | 37.66 | 49.66 |
| raw_all | rawrag_rerank | 19,217 | 166,470 | 99.54 | 7.07 | 27.74 | 46.43 | 63.79 | 75.03 | 21.51 | 53.23 | 68.15 | 77.52 |
| raw_all | ce_lex32 | 19,217 | 82,648 | 99.54 | 34.60 | 49.04 | 52.60 | 56.36 | 58.25 | 45.70 | 52.65 | 56.49 | 58.69 |
| raw_all | ce_hy32 | 19,217 | 570,328 | 99.54 | 36.06 | 51.77 | 56.74 | 62.16 | 65.01 | 47.38 | 56.80 | 62.81 | 65.65 |
| raw_all | single96 | 19,217 | 570,328 | 99.54 | 36.36 | 53.90 | 59.75 | 67.31 | 72.18 | 48.18 | 59.56 | 67.89 | 72.55 |
| raw_all | ce_pair | 19,217 | 548,166 | 99.54 | 22.84 | 46.11 | 56.13 | 62.54 | 65.04 | 42.88 | 57.49 | 63.51 | 65.95 |
| raw_all | pair96 | 19,217 | 548,166 | 99.54 | 26.20 | 50.78 | 60.51 | 69.63 | 74.42 | 47.10 | 63.49 | 71.29 | 75.68 |
| raw_all | lexpair32 | 19,217 | 82,648 | 99.54 | 28.31 | 51.73 | 60.89 | 69.87 | 73.40 | 48.46 | 63.08 | 71.15 | 74.19 |
| raw_all | lexlift10 | 19,217 | 82,648 | 99.54 | 33.16 | 52.27 | 58.40 | 62.99 | 65.40 | 47.65 | 59.36 | 63.62 | 66.52 |
| raw_all | lexlift32 | 19,217 | 82,648 | 99.54 | 33.78 | 54.57 | 61.65 | 69.31 | 72.30 | 49.70 | 62.88 | 70.47 | 73.46 |
| raw_all | ce_max | 19,217 | 570,328 | 99.54 | 25.35 | 51.83 | 60.75 | 70.01 | 75.07 | 47.41 | 62.64 | 71.34 | 76.31 |
| raw_all | ce_lift | 19,217 | 570,328 | 99.54 | 34.67 | 55.62 | 62.84 | 70.86 | 75.41 | 50.32 | 64.08 | 72.27 | 76.26 |


## Strict text budgets

Use density at 1,000 and diminishing returns at 1,500, 3,000 and 6,000 for each representation. The frozen ranking is standardized MiniLM plus BM25. The lower table separates E5 and reranking. These caps apply to every serialized text state. Vector bytes remain payable. To avoid them use a lexical shortlist.

| State | Search | Text tokens | Bytes | Full | @1 | @3 | @5 | @10 | @20 | 128 | 256 | 512 | 1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B1p_B | mini_hy | 813 | 15,245 | 9.88 | 4.55 | 6.02 | 7.07 | 8.43 | 9.88 | 5.16 | 6.19 | 7.98 | 9.80 |
| B1_B | mini_hy | 998 | 27,152 | 9.03 | 4.72 | 7.03 | 7.65 | 8.59 | 9.03 | 7.09 | 7.95 | 8.95 | 9.03 |
| JG_B | mini_hy | 987 | 44,770 | 3.08 | 1.82 | 2.43 | 2.53 | 2.77 | 2.90 | 2.66 | 2.77 | 2.99 | 3.08 |
| raw_density1000 | mini_hy | 995 | 21,502 | 8.89 | 5.55 | 7.53 | 7.88 | 8.59 | 8.89 | 7.11 | 7.88 | 8.59 | 8.89 |
| atom_density1000 | mini_hy | 998 | 53,325 | 11.67 | 7.78 | 9.22 | 9.61 | 10.47 | 11.26 | 9.63 | 10.96 | 11.34 | 11.56 |
| event_density1000 | mini_hy | 998 | 42,975 | 14.99 | 8.79 | 12.10 | 12.76 | 13.94 | 14.99 | 12.86 | 14.03 | 14.99 | 14.99 |
| raw_diverse1500 | mini_hy | 1,496 | 26,210 | 11.80 | 8.07 | 9.80 | 10.42 | 11.10 | 11.69 | 8.57 | 10.15 | 10.88 | 11.48 |
| atom_diverse1500 | mini_hy | 1,497 | 74,352 | 14.35 | 10.16 | 11.41 | 11.95 | 13.10 | 13.52 | 11.85 | 13.21 | 13.71 | 14.13 |
| event_diverse1500 | mini_hy | 1,497 | 65,438 | 20.61 | 10.94 | 15.23 | 16.66 | 18.04 | 20.03 | 16.54 | 18.06 | 20.12 | 20.50 |
| raw_diverse3000 | mini_hy | 2,997 | 56,307 | 24.65 | 14.67 | 18.95 | 20.40 | 21.81 | 23.21 | 16.44 | 19.15 | 21.20 | 22.50 |
| atom_diverse3000 | mini_hy | 2,998 | 173,381 | 27.45 | 13.97 | 17.69 | 19.87 | 21.50 | 23.26 | 20.09 | 21.52 | 23.72 | 25.39 |
| event_diverse3000 | mini_hy | 2,996 | 150,850 | 37.57 | 17.25 | 23.21 | 25.62 | 28.97 | 31.07 | 25.69 | 28.94 | 31.29 | 34.66 |
| raw_diverse6000 | mini_hy | 5,995 | 127,203 | 47.74 | 23.43 | 31.42 | 33.41 | 37.52 | 40.90 | 28.53 | 32.34 | 36.39 | 40.35 |
| atom_diverse6000 | mini_hy | 5,999 | 384,923 | 50.35 | 17.67 | 26.91 | 30.34 | 33.39 | 36.17 | 30.57 | 34.09 | 37.44 | 41.07 |
| event_diverse6000 | mini_hy | 5,621 | 315,893 | 64.24 | 21.84 | 32.19 | 36.83 | 42.97 | 46.98 | 37.08 | 43.28 | 47.84 | 53.01 |


| State | Search | Text tokens | Bytes | Full | @1 | @3 | @5 | @10 | @20 | 128 | 256 | 512 | 1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| event_density1000 | e5 | 998 | 42,975 | 14.99 | 9.72 | 12.81 | 13.85 | 14.80 | 14.89 | 13.70 | 14.80 | 14.99 | 14.99 |
| event_density1000 | ce_hy32 | 998 | 42,975 | 14.99 | 10.41 | 13.66 | 14.14 | 14.70 | 14.99 | 14.08 | 14.70 | 14.99 | 14.99 |
| event_density1000 | ce_lex32 | 998 | 4,026 | 14.99 | 10.52 | 13.44 | 13.86 | 14.29 | 14.47 | 13.86 | 14.29 | 14.47 | 14.99 |
| event_diverse1500 | e5 | 1,497 | 65,438 | 20.61 | 12.79 | 16.99 | 18.08 | 19.70 | 20.33 | 18.08 | 19.51 | 20.33 | 20.50 |
| event_diverse1500 | ce_hy32 | 1,497 | 65,438 | 20.61 | 13.87 | 17.53 | 19.15 | 19.92 | 20.33 | 18.63 | 19.92 | 20.42 | 20.50 |
| event_diverse1500 | ce_lex32 | 1,497 | 6,412 | 20.61 | 13.84 | 16.88 | 18.10 | 18.38 | 18.88 | 18.10 | 18.38 | 18.88 | 19.18 |
| event_diverse3000 | e5 | 2,996 | 150,850 | 37.57 | 19.63 | 26.54 | 29.22 | 32.20 | 34.26 | 28.58 | 32.23 | 34.23 | 36.16 |
| event_diverse3000 | ce_hy32 | 2,996 | 150,850 | 37.57 | 20.36 | 27.88 | 29.77 | 31.63 | 33.21 | 29.53 | 31.83 | 33.21 | 34.93 |
| event_diverse3000 | ce_lex32 | 2,996 | 13,927 | 37.57 | 19.83 | 25.55 | 26.48 | 28.07 | 28.40 | 26.44 | 27.99 | 28.50 | 29.41 |
| event_diverse6000 | e5 | 5,621 | 315,893 | 64.24 | 25.23 | 37.87 | 41.50 | 48.24 | 52.97 | 42.03 | 48.94 | 53.35 | 57.35 |
| event_diverse6000 | ce_hy32 | 5,621 | 315,893 | 64.24 | 28.22 | 39.48 | 42.68 | 47.01 | 49.88 | 42.66 | 47.23 | 50.19 | 52.99 |
| event_diverse6000 | ce_lex32 | 5,621 | 27,564 | 64.24 | 27.59 | 36.96 | 39.08 | 42.50 | 43.75 | 39.47 | 42.78 | 43.75 | 46.35 |


## Uncertainty

Paired changes in percentage points with 20,000 history bootstrap samples, seed 17. Each pair uses exactly the same eligible questions. W/T/L counts histories. Only seven independent units for this calculation, many comparisons, no multiplicity adjustment. Intervals describe sensitivity to these histories. [All cuts, exact sign randomization and individual deltas](tables/report/paired.csv).

| Left | Right | Outcome | Left minus right | 2.5% | 97.5% | W/T/L |
| --- | --- | --- | --- | --- | --- | --- |
| raw_all/ce_lift | raw_all/ce_hy32 | b256 | 7.28 | 4.80 | 9.23 | 7/0/0 |
| raw_all/ce_lift | raw_all/pair96 | b256 | 0.59 | -0.44 | 1.87 | 3/2/2 |
| raw_all/ce_lift | raw_all/lexpair32 | b256 | 1.01 | -1.17 | 2.74 | 5/0/2 |
| raw_all/lexpair32 | raw_all/bm_pair | b256 | 10.63 | 7.94 | 13.14 | 7/0/0 |
| raw_all/lexpair32 | raw_all/ce_lex32 | b256 | 10.43 | 6.28 | 13.67 | 6/0/1 |
| raw_all/lexpair32 | raw_all/mini | b256 | 30.66 | 26.60 | 35.09 | 7/0/0 |
| event_all/pair96 | B1_F/pair96 | full | 11.47 | 7.46 | 15.55 | 7/0/0 |
| event_all/pair96 | B1_F/pair96 | b256 | 8.21 | 6.03 | 10.25 | 7/0/0 |
| event_all/mini | JG_F/mini | full | 1.32 | -3.43 | 6.22 | 4/0/3 |
| event_all/mini | JG_F/mini | b256 | 12.17 | 10.51 | 13.78 | 7/0/0 |
| atom_all/mini | JG_F/mini | full | 16.48 | 10.78 | 21.70 | 7/0/0 |
| atom_all/mini | JG_F/mini | b256 | 15.25 | 13.05 | 17.39 | 7/0/0 |
| event_density1000/mini_hy | event_fifo1000/mini_hy | full | 3.58 | 0.78 | 6.13 | 5/0/2 |
| event_density1000/mini_hy | event_fifo1000/mini_hy | b256 | 4.02 | 1.75 | 6.17 | 6/0/1 |
| event_density1000/mini_hy | B1p_B/mini_hy | full | 5.11 | 0.83 | 8.28 | 6/0/1 |
| event_density1000/mini_hy | B1p_B/mini_hy | b256 | 7.84 | 5.03 | 10.38 | 7/0/0 |


## Acquisition and history

Counts are questions aggregated over the seven histories. First means supported on the first eligible update. Never means no sufficient support at any eligible snapshot. Lost means supported at least once and absent or conflicted at the end. Final, never and lost partition the 1,001. Ever conflict can overlap. Adjacent survival averages per-history retention conditional on prior support. Old-first demonstrates how survival can look perfect despite freezing. The new trajectories project reviewed spans onto exact surviving passages. They are conditional on witness coverage. [Question timelines](tables/history_test/questions.csv) and [per-session transitions](tables/history_test/sessions.csv) include acquisition and the full [lag table](tables/history_test/summary.csv).

| State | First | Never | Lost | Final | Ever conflict | Survival % | Unchanged updates |
| --- | --- | --- | --- | --- | --- | --- | --- |
| atom_all | 778 | 203 | 1 | 797 | 11 | 99.99 | 0 |
| event_all | 624 | 348 | 4 | 649 | 8 | 99.97 | 0 |
| event_density1000 | 303 | 680 | 170 | 151 | 9 | 94.67 | 10 |
| event_detail1000 | 302 | 682 | 171 | 148 | 9 | 94.56 | 21 |
| event_diverse1000 | 310 | 674 | 182 | 145 | 9 | 94.14 | 11 |
| event_diverse1500 | 395 | 583 | 209 | 209 | 9 | 95.09 | 2 |
| event_diverse3000 | 537 | 440 | 185 | 376 | 7 | 97.32 | 0 |
| event_diverse6000 | 624 | 348 | 10 | 643 | 8 | 99.88 | 0 |
| event_fifo1000 | 566 | 414 | 474 | 113 | 9 | 81.03 | 0 |
| event_old1000 | 122 | 871 | 0 | 130 | 0 | 100.00 | 164 |
| event_random1000 | 223 | 769 | 174 | 58 | 2 | 91.36 | 8 |
| raw_all | 996 | 3 | 1 | 997 | 1 | 99.99 | 0 |


## Mechanism at 256 tokens

For each raw question, use the simplest documented sufficient witness layout. A one-record route takes priority, followed by exactly two consecutive same-date records, other same-date evidence, evidence across report dates, or no uncontested route. This stratification uses reference information solely after ranking. Percentages here are pooled within strata. Raw can occasionally support a conflicted item by leaving a conflicting record out.

| Witness layout | n | Mini | Single 32 | Lift | Dense pair 96 | Lexical pair 32 |
| --- | --- | --- | --- | --- | --- | --- |
| one | 515 | 51.07 | 85.05 | 86.99 | 82.72 | 84.85 |
| multi_day | 143 | 5.59 | 9.09 | 10.49 | 10.49 | 8.39 |
| same_day | 200 | 16.00 | 33.50 | 43.00 | 47.00 | 40.00 |
| adjacent | 139 | 15.11 | 37.41 | 68.35 | 74.10 | 77.70 |
| missing | 4 | 25.00 | 0.00 | 0.00 | 0.00 | 0.00 |


The following intervention reuses the same lexical pair scores, changes only which members are emitted, deduplicates and applies the budget. The distinct variant defers repeated dates. The conditional half-budget rule emits both members when they cost at most half the budget together, otherwise the one with higher BM25. Both corpora were already exposed. The two sets of columns use different evidence definitions.

| Delivery | LoCoMo all facts | LongMemEval all sessions | LongMemEval all marked messages |
| --- | --- | --- | --- |
| both | 63.08 | 35.73 | 17.86 |
| first | 55.69 | 54.25 | 28.32 |
| second | 49.44 | 48.80 | 11.11 |
| best | 50.15 | 56.43 | 29.41 |
| distinct | 50.67 | 40.31 | 18.74 |
| half | 62.81 | 55.99 | 28.76 |


LoCoMo lost 5.51 points with the half-budget rule at 128 and 0.27 at 256 versus delivering both. It was identical at 512 and 1,000. The SCAR adaptations yielded 32.09 and 46.85 at 256 with MiniLM and E5. See [all interventions](tables/mechanism_ext_test/summary.csv), [half-budget sensitivity](tables/half/summary.csv) and [transfer results](generalization/ENDPOINTS.md).

## Failure accounting

Micro counts, with mean fractional evidence recall as a history macro percentage. Absent and conflict count failed retrievals with those full-state statuses. Search means all required evidence was present but the prefix failed. Partial overlaps failures. Foil is full affirmative support for a concrete adversarial premise out of 334. It is a risk indicator. The 154 excluded questions have no score. [Inspect evidence](tables/report/evidence.jsonl.gz) or [read examples](CASES.md).

| Recipe | Complete | Absent | Conflict | Search | Partial | Fractional % | Foil |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B1p_B/mini | 58 | 901 | 4 | 38 | 51 | 8.28 | 0 |
| B1_B/mini | 80 | 909 | 2 | 10 | 72 | 11.13 | 1 |
| B1_F/mini | 388 | 461 | 7 | 145 | 119 | 44.20 | 0 |
| JG_F/mini | 322 | 361 | 2 | 316 | 122 | 37.54 | 0 |
| raw_all/mini | 325 | 3 | 0 | 673 | 81 | 35.94 | 0 |
| raw_all/lexpair32 | 637 | 3 | 1 | 360 | 107 | 67.92 | 0 |
| raw_all/ce_lift | 644 | 3 | 1 | 353 | 108 | 69.23 | 0 |
| atom_all/pair96 | 602 | 194 | 10 | 195 | 131 | 66.74 | 1 |
| event_all/pair96 | 521 | 344 | 7 | 129 | 156 | 59.46 | 0 |
| event_density1000/mini_hy | 141 | 842 | 8 | 10 | 77 | 17.35 | 0 |


## Agreement on actual delivered sets

Another AI reader saw the required premises and delivered text, shuffled across methods, with record sets in original order. First four rows were fixed in advance, final three extended the same 70 questions. Counts are paired decisions. No reader is a human gold standard. A disagreement in either direction is plausible. [Original second reads](reread/checks.csv) and [extension](extension/checks.csv).

| State | Rank | Both yes | Only initial | Only second | Both no |
| --- | --- | --- | --- | --- | --- |
| event_density1000 | mini_hy | 9 | 3 | 2 | 56 |
| raw_all | ce_pair | 43 | 0 | 1 | 26 |
| raw_all | ce_lift | 46 | 1 | 0 | 23 |
| raw_all | ce_hy32 | 41 | 0 | 4 | 25 |
| raw_all | lexpair32 | 46 | 1 | 2 | 21 |
| atom_all | pair96 | 47 | 3 | 0 | 20 |
| event_all | pair96 | 34 | 3 | 2 | 31 |


## Deployment and maintenance

The passive UTF-8 format is used in the main tables. The following standalone containers use a four-byte payload length and DEFLATE on the text. Switch also encodes repeated speakers by exception. All reverse to exactly the original normalized text. Event and atomic streams reverse to their own generated text. Add key bytes separately if using dense retrieval.

| State | Text tokens | UTF-8 bytes | Compressed bytes |
| --- | --- | --- | --- |
| raw | 24,382 | 91,579 | 28,436 |
| raw_all | 19,217 | 82,648 | 27,405 |
| switch | 17,907 | 77,673 | 26,882 |
| B1_F | 6,912 | 31,102 | 9,606 |
| JG_F | 14,071 | 54,983 | 17,152 |
| B1p_B | 813 | 3,835 | 1,764 |
| B1_B | 998 | 4,332 | 1,835 |
| JG_B | 987 | 3,627 | 1,313 |
| event_all | 5,711 | 28,042 | 9,620 |
| atom_all | 10,495 | 51,511 | 15,343 |
| event_density1000 | 998 | 4,026 | 1,681 |
| event_diverse1500 | 1,497 | 6,412 | 2,787 |
| event_diverse3000 | 2,996 | 13,927 | 5,474 |
| event_diverse6000 | 5,621 | 27,564 | 9,509 |


Generation and verification totals over 202 updates. Prompt and output tokens both count. New writer seconds are allocated batch time on the Spark excluding engine startup. Earlier timings used different batching and are not a latency comparison. The event and atom costs are shared by all their admission policies inside this experiment, charged once per separate deployment. [Per-call traces](tables/report/writer.csv).

| Writer | Calls | Gen tokens | Checks | Check tokens | Total per update | Generation s | Verification s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B1_B | 202 | 622,260 | 0 | 0 | 3,080.50 | 19,160.40 | 0.00 |
| B1_F | 202 | 971,329 | 0 | 0 | 4,808.56 | 7,878.18 | 0.00 |
| B1p_B | 202 | 472,884 | 0 | 0 | 2,341.01 | 15,976.37 | 0.00 |
| JG_B | 202 | 539,461 | 221 | 350,851 | 4,407.49 | 11,217.60 | 2,360.26 |
| JG_F | 202 | 1,900,151 | 340 | 579,529 | 12,275.64 | 12,687.86 | 2,896.13 |
| raw | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 |
| event | 202 | 223,429 | 0 | 0 | 1,106.08 | 83.19 | 0.00 |
| atom | 202 | 244,754 | 0 | 0 | 1,211.65 | 154.43 | 0.00 |


Warm, one-query, model-resident latency in milliseconds from question string through returned prefix. All queries measured for the standalone raw lexical recipes, 20 questions per history for other methods. CE counts are scored examples in one batch. The live sample excludes network, model startup and index opening. [Full service measurements](tables/report/live.csv).

| State | Rule | N | Median | p95 | CE examples | CE input tokens |
| --- | --- | --- | --- | --- | --- | --- |
| raw_all | e5_spread | 140 | 2.86 | 3.21 | 0.00 | 0.00 |
| raw_all | ce_hy32 | 140 | 7.95 | 9.07 | 32.00 | 1,684.90 |
| raw_all | lexlift10 | 140 | 8.67 | 10.69 | 28.32 | 2,202.16 |
| raw_all | single96 | 140 | 20.71 | 23.14 | 96.00 | 5,067.34 |
| raw_all | hylift32 | 140 | 28.69 | 33.84 | 88.84 | 6,816.53 |
| raw_all | mini_hy | 140 | 1.53 | 1.68 | 0.00 | 0.00 |
| raw_all | pair96 | 140 | 31.63 | 37.28 | 96.00 | 8,271.36 |
| raw_all | ce_pair | 140 | 11.40 | 13.27 | 32.00 | 2,803.89 |
| raw_all | lexlift32 | 140 | 27.60 | 32.67 | 89.30 | 6,942.60 |
| raw_all | bm25 | 140 | 0.06 | 0.08 | 0.00 | 0.00 |
| B1_F | pair96 | 140 | 29.31 | 40.07 | 96.00 | 8,486.29 |
| JG_F | pair96 | 140 | 26.05 | 30.62 | 96.00 | 5,942.42 |
| event_all | ce_hy32 | 140 | 5.39 | 6.06 | 32.00 | 1,092.64 |
| event_all | pair96 | 140 | 16.75 | 18.94 | 96.00 | 5,061.09 |
| atom_all | pair96 | 140 | 15.41 | 18.28 | 96.00 | 4,657.83 |
| event_density1000 | ce_hy32 | 140 | 5.35 | 6.03 | 32.00 | 1,102.14 |
| event_diverse3000 | ce_hy32 | 140 | 5.44 | 6.07 | 32.00 | 1,118.31 |
| raw_all | bm_pair | 1489 | 0.16 | 0.18 | 0.00 | 0.00 |
| raw_all | lexpair32 | 1489 | 10.07 | 11.71 | 32.00 | 2,976.36 |


## Pareto sets

The grid retains every nondominated configuration, including equivalent ties. The two benefits are Full and complete recall at 256. Additional cost dimensions enlarge the frontier. A one-byte difference between nearly full states can preserve a point, so review the uncertainty before choosing. The raw alternative codec has its own measured deployment table above. It is separate from the matched primary grid.

- [17 configurations](tables/report/frontier_text.csv) for serialized tokens.

- [32 configurations](tables/report/frontier_bytes.csv) for deployed bytes.

- [139 configurations](tables/report/frontier_compute.csv) for text tokens, deployment bytes, maintenance tokens and CE evaluations.

- [33 configurations](tables/report/frontier_live.csv) for text tokens, bytes, maintenance and median latency on the measured subset.

- [17 configurations](tables/report/frontier_steady.csv) for bytes and median latency on the measured subset.

CE counts understate longer pair inputs and exclude embedding work. Use the latency frontier where measured. E5 dual granularity achieves strong event recall but incurs two vector arrays. A text cap alone cannot bound deployment bytes.
