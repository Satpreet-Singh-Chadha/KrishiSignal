# Scalability and feasibility

## Current implementation (measured)
A local monolith with SQLite WAL, a composite scope index, stable hashed document-embedding cache, cached embedding calls (scalar on event API; batch-capable self-host profile), bounded candidate groups and a cap of 5,000 reports per analysis. It avoids repeated model inference for identical report text. Exact cosine over active group leaders, exact dense retrieval over filtered reports; **no ANN index, no national-scale deployment; live small-corpus retrieval measured on participant Windows run, no national-scale or standalone inference benchmark.** GUI filters and eight-group pagination; server serializes analysis and returns scoped evidence in one response. Do not expose current HTTP server as a public multi-user service.

| Mechanical synthetic workload | Ingest | Lexical grouping | Median lexical search |
|---|---:|---:|---:|
| 1,000 records | 0.0365 s | 0.0180 s | 9.966 ms |
| 5,000 records | 0.1762 s | 0.1136 s | 40.835 ms |

Measured in `evaluation/benchmark.json` on one build environment, repeated texts and distinct IDs with distributed state/crop buckets. This deliberately cheap workload is not a real-user load test. Worst-case leader comparisons can be quadratic in an active bucket; search rebuilds matrices from cache. Timings do not include Param inference, network, load or large payload transfer.

## Measured historical semantic benchmark (17 Dec)

| Measure | Actual result |
|---|---:|
| Reference reports / held-out queries | 1,000 / 100 |
| Native dimensions | 2,048 |
| Matrix size (float32) | 8,192,000 bytes (8.192 MB) |
| Median local semantic retrieval | 1.121 ms |
| p95 local semantic retrieval | 1.514 ms |
| Median local BM25 | 1.714 ms |
| Index and query wall time | 741.98 s |

Source: [participant's historical benchmark](evaluation/historical_benchmark.json). Retrieval timings exclude API and initial indexing; the wall time includes API, cache and local work. This is an exact-search benchmark, not concurrent load or standalone model throughput. Runtime still caps analysis at 5,000 reports per scope. The benchmark is not a national-scale clustering test.

## Capacity projections (assumptions, not benchmarks)
Projected self-host configuration of 512 dimensions × 4 bytes per float32 = 2,048 bytes/vector. Assume one vector per unique report, no cache reuse; exact same text can reduce embedding count. At 256 dims, halve raw storage; at 1,024, double; at 2,048, quadruple. Test quality before lowering dimension. Decimal GB below. Hypothetical ANN/index overhead 1.5–2.5× raw vectors (not measured; vendor/index-specific), separate metadata, replication and backups excluded.

| Unique reports | Raw vectors | Illustrative ANN total | Index at assumed 50 docs/s | Index at assumed 200 docs/s |
|---:|---:|---:|---:|---:|
| 1,000 | 2.048 MB | 3.07–5.12 MB | 20 s | 5 s |
| 100,000 | 204.8 MB | 307–512 MB | 33.3 min | 8.3 min |
| 1 million | 2.048 GB | 3.07–5.12 GB | 5.56 h | 1.39 h |
| 10 million | 20.48 GB | 30.72–51.2 GB | 55.56 h | 13.89 h |

Model provider reports 688 docs/s on H100 in its launch benchmark ([BharatGen blog](https://bharatgen.com/blogs/introducing-param-2-embedding-model/)); our throughput assumptions 50/200 docs/s are illustrative scenario variables, not estimates of a specific GPU. Input lengths, batch size, rate limits, IO and memory dominate real throughput. Cost scenario: assuming ₹100–300/GPU-hour (arbitrary planning inputs, not current vendor quotes), 1M embeddings cost ~₹139–1,667 at 50–200 docs/s; 10M ~₹1,389–16,667 for embedding compute alone, excluding storage, inference for user queries, egress, engineering, failover, tax. Formula: records / throughput / 3,600 × hourly GPU rate. The participant event run verified native 2,048 dimensions and scalar input. Native raw storage is 4× the 512-dimensional projection: 8.192 MB (1k), 819.2 MB (100k), 8.192 GB (1M), 81.92 GB (10M). Reduced-dimension quality was not tested. The participant measured 1,465.003 ms median and 2,147.61 ms p95 on the 48-report authored test; no standalone throughput or load claim. Event API cost/limits unknown after expiry. Do not represent this as quoted pricing or committed budget. For continuously running GPU, at those hypothetical rates, 730 hours/month costs ₹73,000–219,000 before other charges; batching/on-demand scheduling may reduce utilisation costs. One embedding request per unique new report and one per search query; cache/reuse reduces duplicate report calls. Avoid using expensive live inference to recreate existing vectors.

## Production architecture roadmap
1. **Pilot (1k–100k):** Secure tenant boundary and authorised ingestion, canonical crop/location IDs, time windows and officer role. Store metadata in Postgres with source identifiers; persist normalized vectors. Job queue for embedding, rate-limited workers; retries/idempotency; track missing embeddings separately. Keep chronological grouping as explainable baseline. Benchmark on real, bilingual-labelled cases. API controls, SSO, audit and encrypted storage.
2. **Regional (100k–1M):** pgvector HNSW or FAISS HNSW with partitions by state/crop/time; exact cosine verification of retrieved candidates (not a learned reranker). Metadata + date filters before/within ANN. Use group representative/centroid indexes, adaptive candidate size and merge/split review. Persist group IDs and immutable audit log, not rebuilt ephemeral leaders. ANN recall vs exact on held-out corpus. Ingest updates asynchronously; aggregate weekly signal counts incrementally rather than recompute global history. Stream pagination and evidence on demand.
3. **National (1M–10M):** Partition/shard by tenant/region, separate active issue index from archived vectors, cache hot queries with privacy/retention rules, replicas, monitoring, GPU workers, disaster recovery, queue backpressure. Measure P50/P95 end-to-end latency (separate encoding, ANN and DB), per-language quality, ingestion throughput, memory, cost and officer review times on real distributions. Target numbers only after pilot, not promises. Secure self-hosting uses official Param 2 weights with appropriate GPU(s); model server and index can scale independently. Never switch to an unapproved model.

## Adoption and commercial feasibility
Start with a small FPO/extension office or university research partner using an authorised historical export and human-reviewed cases. KPI: report triage time, proportion correctly merged, false merge cost, response closure time. A paid institutional subscription or per-report deployment could be explored; no verified willingness-to-pay, signed customers, forecast revenue or government integration. Local self-hosting for sensitive data may be preferable to a third-party API. A pilot must include review workflows, consent/legal basis, privacy and multilingual accessibility.
