# Baselines and archive reconciliation

**All seven reported combinations of storage, full support and 256-token recall check out to the stated precision. They use different search budgets.** Comparing event and atom memory against raw under the same ranker gives a clearer measure of the cost of rewriting.

## What was checked

The [retrieval study](https://github.com/djbu3/Compress/tree/bdae20aafa203849c74c39ce28a6eec446eb8a5f/experiments/2026-12-13_locomo_retrieval) and subsequent private discovery archive use the same [LoCoMo release](https://github.com/snap-research/locomo/tree/3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376). The [discovery ZIP digest](resources/prior.sha256) and [manifest check](logs/archive.log) identify the source. The [upstream hashes](provenance/upstream.sha256) distinguish both private `REPORT.html` dashboards, the discovery `FRONTIER.html`, source files and tables. The old dashboards contain private research material and remain in their original directories.

[Prior replay](src/prior.py) retokenized snapshots, decoded the speaker-switch archive, reapplied the frozen witness judgments to saved rankings and reproduced all ten cuts for 69 representation–search combinations to within 0.000001 percentage points. It checked per-question status, prefix count and cost. It reused neural rankings and evidence decisions. Agreement establishes reproducibility conditional on those decisions. In the older blinded AI reread of 70 delivered sets per method, five event-pair, three atomic-pair and three raw lexical-pair calls disagreed. These were AI assessments. Exact scoring cannot eliminate semantic label error.

### Seven exposed comparison histories

The [protocol](PROTOCOL.md) separates the 41 pilot and 26/30 development from histories 42, 43, 44, 47, 48, 49 and 50. Endpoint means weight histories equally across 1,001 positive questions. The 334 concrete foils and 154 exclusions stay outside recall. All three rightmost columns report percent complete support in a strict 256-token prefix of whole records. A dash denotes a missing archived comparison.

| Representation | Serialized tokens | Upkeep tokens/update | Full % | MiniLM single | BM25 pair 32 | Dense pair 96 |
|---|---:|---:|---:|---:|---:|---:|
| Capped B1p digest | 813 | 2,341 | 9.88 | 5.99 | — | — |
| Capped B1 list | 998 | 3,080 | 9.03 | 8.01 | — | — |
| Capped JG | 987 | 4,407 | 3.08 | 2.90 | — | — |
| Capped event density | 998 | 1,106 | 14.99 | 14.24 | — | — |
| B1 patch | 6,912 | 4,809 | 53.51 | 38.57 | 42.07 | 43.55 |
| Joint greedy JG | 14,071 | 12,276 | 63.66 | 31.78 | 41.66 | 43.43 |
| Events | 5,711 | 1,106 | 64.98 | 43.95 | 47.28 | 51.76 |
| Atoms | 10,495 | 1,212 | 80.14 | 47.03 | 54.59 | 60.28 |
| Raw, dates factored | 19,217 | 0 | 99.54 | 32.42 | 63.08 | 63.49 |

[All cuts and byte charges](tables/prior.csv) · [Per history](tables/prior_by_history.csv) · [Run record](logs/prior.time). The previously quoted capped event 14.03% uses the MiniLM–BM25 hybrid. Raw's higher-cost lift reaches 64.08% at 88.78 mean cross-encoder scores. The simple 32-pair control is 1.01 points behind on unrounded values. Its raw singleton counterpart reaches 52.65%.

**Two discrepancies matter.** The first dashboard's raw 24,382 tokens include repeated speaker and date fields. The second's 19,217 factor dates, and 17,907 also encode speaker changes. Decoding recovers identical normalized text. At 32 lexical pairs the latter needs zero saved vectors, with 26,882 mean bytes in the DEFLATE container including its length field. The primary grid bills uncompressed date-factored text at 82,648 bytes. The earlier dashboard charged explicit offsets. Do not combine those physical layouts. Also, comparing the original frozen MiniLM results with the discovery rerun for B1p, patch, JG and raw found one changed @5 outcome. History 50, JG question index 91, premise 122 moved from rank six to five. JG therefore reads 27.62% and 27.73% respectively, with 31.78% at 256 in both. CPU and Spark encoding paths differ. The cause of that rank change is unresolved.

## Construction and admission

The earlier three-session comparison used 11 eligible positives. Counts below are stored / delivered by BM25 at 256. F favors preservation and B caps serialized text at 1,000.

| Track | B1 direct | B2 revised | JS joint integer | C2 targeted |
|---|---:|---:|---:|---:|
| F | 7 / 6 | 7 / 6 | 6 / 4 | 3 / 3 |
| B | 2 / 2 | 2 / 2 | 5 / 5 | 5 / 4 |

JG and JS jointly produced atoms and alternatives. C2 added at most one dual-guided stage. Screening allowed 24 checks over two batches. The earlier `research/POOLS.md` found zero improvement in covered targets or tokens over greedy on 355 fixed matrices. C2 missed 45 of 243 targets versus 43 for JS in nine paired updates at 5,980 extra tokens. Those are operational targets. The seven-history comparisons include JG. There is no comparable seven-history B2, JS or C2 result here.

Across 202 updates, [Qwen3-4B-Instruct-2507-FP8](provenance/model_manifest.json) generated each event or atom stream independently in one current-session call per update, temperature zero, seed 17, output ceiling 640. Combined prompt and output totals were 223,429 and 244,754 respectively with zero maintenance verification calls. JG F used 1,900,151 generation tokens plus 579,529 across 340 checks. JG B used 539,461 plus 350,851 across 221 checks. Table upkeep charges both. Precomputed streams save research work. Each deployed writer still pays its own costs. [Pilot](provenance/pilot_prompts.json), [development](provenance/dev_prompts.json), [later templates](provenance/final_prompts.json), [initial session writer](provenance/writer_v1.py) and [revised session writer](provenance/writer.py) are preserved. Historical QA templates were unused here.

[Development](tables/dev/summary.csv) compared FIFO, oldest, detail, density and diminishing-return diversity against date bundles, neighbor and cross-date credit, exact linear and adjacency objectives, shuffled adjacency and lossless subject factoring. [No new method cleared the gate](design/selected.json). [Matched replay](tables/hold/summary.csv) uses event, raw and atom streams at all four caps. [Random priority controls](tables/thin/summary.csv) sample 12 seeds. Each new decision uses the retained serialization and current arrival. [Replay](src/replay.py) loads the original simple-policy trajectories where available.

## Retrieval and published components

[Model pins](provenance/retrievers.json) include normalized 384-dimensional MiniLM and E5 keys stored as FP16. BM25 uses distinct lowercase query terms, k1 = 1.5 and b = .75. Hybrid sums standardized scores. Lines above 96 Qwen tokens split near 64. Pairs overlap by one record within a visible report date. The MS MARCO MiniLM cross-encoder reranks the top 32 lexical or 96 dense windows. First appearances are emitted in window order. The [capped follow-up](src/capce.py) rebuilds shortlists from surviving text, reuses only identical query and window scores and [measures eight live queries](ce/src/matched_ce.py) per history and configuration. Equal score counts can have different token costs. Cached `rank_us` excludes online query encoding.

The older discovery `BASELINES.md` and `tables/report/systems.csv` document these **component tests** on raw text, with 256-token comparison percentages. They do not reproduce full published systems.

| Pinned upstream | Archived implementation and outcome |
|---|---|
| [DyCP](https://github.com/emorynlp/DyCP/blob/ace286c0affbc201b7f5ec052e66fb59f74cc544/dycp.py) | Official KadaneDial over nonoverlapping pairs, MiniLM replacing Contriever, chronological spans. 4.89%. |
| [Agent-memory-bench](https://github.com/thomasfevre/agent-memory-bench/blob/6cedf162c6e145ae5be8e6dcd642c6a9f2a26e64/src/locomo_hybrid_fusion.py) | Official weighted reciprocal-rank fusion, equal weights, offset 60 and full singleton lists. 45.20%. |
| [MemFit](https://github.com/mitchellpiehl/MemFit/tree/a0ea0112615aa5cd9364d7a7afec0bee10825977) | Local 70/30 dense–lexical fusion, speaker and calendar bonuses, no summary or feedback. 46.19%. |
| [Raw-RAG](https://github.com/Litmeb/RAW-RAG/tree/95639191e9547219b426710e50fe1a36235e26fc) | Local 256-token chunks with 32 overlap, MiniLM retrieval, local reranking, expand 15 chunks. 53.23%. |
| [ContextFact](https://github.com/JiayuHuang01/ContextFact/tree/cbdc5c1e445ad7e7b25be18f9869c2d45bf94dcb) | Adjacent-unit diagnostic only, MiniLM pair search without reranking or entity reconstruction. 35.32%. |

From the experiment root with the three previous private directories beside it, use the following checks. The [runner](run) supports an alternate discovery directory through `DISCOVERY`. Paths in the upstream checksum list assume the original layout.

~~~bash
sha256sum --check --quiet provenance/COPIES.sha256
sha256sum --check --quiet provenance/upstream.sha256
./measure prior ./run src/prior.py
~~~

<details>
<summary>Exact comparison of the two dashboard generations</summary>

This diagnostic compares the frozen CPU and discovery Spark status arrays by question. Positions 0, 3 and 8 in the earlier sequence correspond to 0, 3 and 7 in discovery. The older sequence included a 64-token cutoff. Output is limited to discrepancies and aggregate rates.

~~~bash
python3 - <<'PY'
import gzip, json, csv, statistics, pathlib
d=pathlib.Path('../locomo_discovery')
for arm in ['B1p_B','B1_F','JG_F','raw_all']:
    grid=list(csv.DictReader((d/'tables/report/systems.csv').open()))
    run=next(v['folder'] for v in grid if v['arm']==arm and v['rank']=='mini')
    totals=[]
    for h in ['42','43','44','47','48','49','50']:
        ref='raw' if arm=='raw_all' else arm
        s=json.loads((d/f'snap/{h}/{ref}.json').read_text())
        old=next(r for r in map(json.loads,gzip.open(d/f'frozen/scores/review/conv-{h}.jsonl.gz')) if r['key']==s['source_key'])
        assert old['digest']==s['sha']
        now={a[0]:a for a in map(json.loads,gzip.open(d/f'tables/{run}/audit/{h}/{arm}/mini.jsonl.gz'))}
        rows=[(r,now[r['q']]) for r in old['results'] if r['kind']=='positive']
        assert all(a['kind']==b[1] for a,b in rows)
        for a,b in rows:
            if a['status'][3]!=b[4][3]:
                print(arm,h,a['q'],a['status'][3],b[4][3],[(x,v,b[8][x]) for x,v in a['start'].items() if v!=b[8][x]][:5])
        totals.append([100*sum((v['status'][i] if i<11 else w[4][i-11])=='E' for v,w in rows)/len(rows) for i in [0,3,8,11,14,18]])
    print(arm,[round(statistics.mean(col),3) for col in zip(*totals)])
PY
~~~

</details>
