# Local text comparators

This module receives text only. Its role is to test whether retrieval over unparsed text recovers the required records, especially under lexical shift and reversal, before attributing any gain to a learned structured writer. See the [prospective plan](PLAN.md).

## Provenance

The [MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) describes the 384-dimensional embedding and attention-mask mean pooling. The cached copy was traced to [revision 1110a243](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41) via the prior local asset registry. The [MS MARCO TinyBERT model card](https://huggingface.co/cross-encoder/ms-marco-TinyBERT-L2-v2) identifies a query-document cross-encoder. Public model files were downloaded by HTTPS from [revision 81d1926f](https://huggingface.co/cross-encoder/ms-marco-TinyBERT-L2-v2/tree/81d1926f67cb8eee2c2be17ca9f793c7c3bd20cc). Only public model identifiers were sent. No model service, training or prompt was used. Both models are shared frozen controls. This CPU reranker is smaller than the previous studies' MiniLM-L6 cross-encoder. Compare methods within this benchmark only.

Use Python 3.12, torch 2.7.1+cpu, transformers 4.53.3, tokenizers 0.21.4, safetensors 0.8.0 and numpy 2.2.6. From the learned_structures directory run

```bash
bash textbase/download.sh
bash textbase/test.sh
```

The downloader fetches missing files only. Set TEXT_DENSE_MODEL and TEXT_CE_MODEL to writable checkpoint directories for other installations. The two manifests contain SHA-256 values for the exact five files in each checkpoint. The loader validates them, disables remote code, forces local-only safetensors and uses eval mode with no gradients. No pretrained weight files are included here.

## Interface

```python
from textbase.api import load
ranker = load()
orders = ranker.run(["Ali helped Jo.", "Jo helped May."], ["Who helped May?"])
print(orders["ce"], ranker.cost, ranker.load_ms)
```

Provide lists of one or more plain strings. The compatible keys are bm25, dense, hybrid and ce. For each key the output matrix has one row of zero-based document positions per query. Each row is a complete permutation. A document can carry context only when charged to the corresponding memory and output budget. BM25 uses Unicode alphanumeric strings. Dense uses float32 masked-mean, unit-normalized embeddings, exact dot products and batches of 32. Hybrid adds the two reciprocal ranks offset by 60. CE scores only the first ten hybrid pairs with a joint query-document pass in batches of 64. All remaining ranks retain their original hybrid order. The input limits are 256 WordPieces for dense and 512 for the joint model including separators. Truncation affects scores only. The caller grades the complete emitted observations at their actual cost. A strong head score cannot certify directed evidence selection.

## Accounting

ranker.cost[method] stores index_ms and search_ms **totals for that call**. Divide search_ms by query count for mean batch throughput per question. Query batches may amortize overhead. This does not estimate interactive single-question latency. Dense includes both tokenization and encoding, hybrid includes BM25 and dense, and CE includes all three previous steps plus joint reranking. Summing the four times double counts shared work. ranker.load_ms includes both model loads, file validation and framework setup. Each call reindexes the provided strings. No per-history vectors or document indexes survive the call. Each ephemeral dense key occupies 1,536 bytes, before container overhead. The shared model parameter counts are 22,713,216 for MiniLM and 4,386,049 for TinyBERT. They are additional to per-history storage.

The [invented smoke test](smoke.log) passed the ranking, repeatability, coverage and single-record checks. The standalone process took 7.81 s including a 6.91 s initialization and peaked at 438,356 KiB. The repeated warm batch of 12 invented records and four queries took 0.085 s for all controls together. The full cold process exceeded five seconds. These are local smoke timings only, with possible concurrent machine activity. No benchmark examples were used for implementation checks.
