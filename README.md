# KrishiSignal
### Every farmer's concern. One collective signal.
**Multilingual agricultural incident coordination · BharatGen Embeddathon 2026 · IIT Bombay**

[**Explore the public interactive demo**](https://satpreet-singh-chadha.github.io/KrishiSignal/) · [Evaluation](EVALUATION.md) · [Pitch deck](extra/KrishiSignal_Pitch.pptx) · [Scalability](SCALABILITY.md) · [Run locally](#run-locally)

> The public demo replays actual recorded Param 2 results; it is not a live inference endpoint. The downloadable local application supports live Param 2 through authorised credentials and has an explicitly selected keyword baseline.

## Why KrishiSignal

Agricultural extension teams receive similar concerns in different languages and wording. Reviewing them individually can hide patterns. ICAR–IASRI documented over 30 million Kisan Call Centre query-call records in its 2022 newsletter (historical volume, not a current count). KrishiSignal helps extension officers, Farmer Producer Organisations (FPOs), NGOs and helpline supervisors find related reports, review evidence and coordinate investigations. It does **not** diagnose diseases, write answers or prescribe treatment.

**Collect → Link → Review → Act.** Import reports or submit field text; retrieve semantically related concerns; inspect crop, location, time and original text; assign a field investigation, save its status and export the review queue.

![Local historical workspace with the keyword baseline selected](extra/dashboard.png)
*Actual local screenshot of the historical excerpt, keyword mode; not a live Param screenshot.*

## Evidence at a glance

| Experiment | Measured result | Interpretation |
|---|---|---|
| Controlled multilingual retrieval | 95.83% cross-language top-1 vs 12.50% BM25 | 23/24 vs 3/24 positive queries; five tested languages |
| Controlled issue grouping | F1 81.19% vs 1.65% Jaccard | 48 authored reports grouped into 14 vs 47; missed links remain |
| Historical retrieval | 28% top-1 label agreement vs 24% BM25 | 1,000 reference reports, 100 held-out queries, 20 states |
| Threshold stress test | 7/12 → 0/12 unrelated queries accepted | All 12 positives retained; experimental cutoff only |
| Local semantic retrieval | 1.514 ms p95 at 1,000 vectors | Precomputed 2,048-dimensional matrix; excludes API/index creation |

These are actual participant-run experiments, not production accuracy guarantees. The controlled sets are authored, not independently validated. Historical crop/query-type labels are weak relevance proxies (including numeric/noisy values), not verified same incidents. See the full [evaluation](EVALUATION.md) and raw evidence files for failures and protocol.

## Run locally

Requires Python 3.11–3.13 and NumPy. From the repository root:

```sh
python -m pip install -r requirements.txt
python src/app.py
```

Open http://127.0.0.1:8765. Without credentials, choose the explicit keyword baseline and inspect the saved model evaluation. Select the historical excerpt, authored scenario or imported workspace. Filter by state/crop; search, submit an illustrative report, inspect evidence and assign a task. Tasks persist locally in SQLite.

### Live Param 2 (authorised team access only)

```sh
python src/connect_param.py
```

Enter the private event key at the hidden prompt. Windows uses PowerShell HTTP transport (verified on the participant computer); other systems use Python HTTP. The connector probes the endpoint, detects vector dimensions, and launches the local app. A new evaluation is optional (`python src/connect_param.py --evaluate`), consumes quota and overwrites `evaluation/evaluation.json`; preserve the original evidence before any rerun. Event access is temporary. Do not publish or proxy the team key. The public demo does not require it.

### Architecture and feasibility

```text
CSV / field report -> validation + partial redaction -> SQLite reports
                                 |
                     Param 2 embedding adapter (only AI)
                                 |
                 normalized float32 vectors + cache
                                 |
         exact cosine search / bounded chronological grouping
                                 |
            evidence + review signals -> investigation queue
```

Python standard-library HTTP server, NumPy, SQLite WAL and vanilla HTML/CSS/JS. Chronological leader grouping compares active same-state, exact-crop reports within 14 days; cosine cutoff 0.78. Keyword baseline: BM25 retrieval and Jaccard grouping (0.40). Production semantic search cutoff remains >0.55; experimental 0.80 is **not deployed**. Recent vs prior seven-day counts are review heuristics relative to latest date in scope. Group identifiers depend on leaders/configuration and may change with backfills. No silent fallback. Scope cap 5,000 reports; exact search, no deployed ANN index. Groups represent related reported concerns, not confirmed disease events or unique farmer counts.

## Every model call (competition disclosure)

**Param 2 Embedding is the sole AI model.** No LLM, reranker, translation, speech or vision model. All inference uses `src/embeddings.py` (Windows HTTP transport: `src/windows_transport.py`). All ranking, grouping, trend calculation, evaluation and replay use deterministic computation.

| Call path | Input and trigger |
|---|---|
| `src/connect_param.py` | Fixed greeting; explicit model probe/dimension detection before live launch |
| `src/smoke_param.py` | Two authored phrases; optional live smoke test |
| `src/engine.py` → `Param.encode` | Report texts on Param dashboard/grouping/search/export; cached document misses only |
| `src/engine.py` → `Param.encode(cache=False)` | Search text once per nonempty Param query |
| `src/evaluate.py --live` | Original authored corpus and test inputs via the same embedding paths |
| `src/upgrade/calibrate.py` | Probe, original corpus and authored stress queries; cached embeddings |
| `src/upgrade/real_benchmark.py --live` | Probe, eligible historical document/query texts; cached embeddings |

Event request: POST `https://api-3cf4b59f.bharatgen.com/v1/embeddings`, Bearer header, JSON `{"model":"param2-embedding","input":"..."}`. Scalar input; event returns 2,048 dimensions. No unsupported instruction or dimension fields assumed. Official self-host profile allows documented batch input, dimensions and query instruction. Normalise and validate vectors; bounded retries; cache keyed by model configuration, input and instruction. No model calls during ingestion alone, keyword mode, investigation updates, evidence replay or packaging. The optional OGD downloader is a conventional data fetch, not a model. No secret is included in the demo.

## Evaluation and reproducibility

### A. Controlled multilingual retrieval and grouping

48 authored reports across eight topics, 24 positive paraphrases and three unrelated queries. English, Hindi, Marathi, Odia, Kannada. Same-author dataset; not independently human validated. Cross-language-only metrics remove same-language documents before ranking. Raw original detailed JSON and returned texts are retained: [results](evaluation/evaluation.json), [queries](evaluation/queries.csv), [corpus](evaluation/corpus.csv), [returned reports](evaluation/returned_reports.csv), [original audit](evaluation/EVIDENCE_AUDIT.md).

| Metric | Keyword baseline | Param 2 |
|---|---:|---:|
| Top-1 topic agreement | 79.17% | **100.00%** |
| Cross-language-only top-1 | 12.50% | **95.83%** |
| Cross-language-only Recall@5 | 5.21% | **88.54%** |
| Mixed-language Recall@5 | 29.17% | 72.92% |
| Pairwise grouping precision | 100.00% | 100.00% |
| Pairwise grouping recall | 0.83% | 68.33% |
| Pairwise grouping F1 | 1.65% | **81.19%** |
| Unrelated queries returning hits | 0/3 | 1/3 |
| Groups from 48 reports | 47 | 14 |

Cross-language Recall@5 improved about 17× on this controlled corpus. A 48-to-14 group reduction is not a measured time saving. Median API-inclusive query latency 1,465 ms; p95 2,148 ms, including first-run indexing work in the timing distribution.

### B. Historical weak-label retrieval

100,000 source rows processed; 1,000 reference records and 100 disjoint held-out query texts sampled with seed 20261217. 20 states, 323 crop/query-type categories, dates 2009–2025. Same candidate set for both methods. No labels passed into embedding or BM25. Crop + query type is a weak relevance proxy; numeric labels and broad categories limit interpretation. No multilingual accuracy claim from this experiment.

| Metric | BM25 | Param 2 |
|---|---:|---:|
| Top-1 crop/query-type agreement | 24.00% | **28.00%** |
| Precision@5 | 14.60% | 16.00% |
| Recall@5 | 14.58% | 16.47% |
| MRR@5 | 30.18% | 34.02% |

Measured precomputed semantic matrix: 8,192,000 bytes; median local retrieval 1.121 ms, p95 1.514 ms. Index and query wall time 741.98 s (API/cache/local work). [Full historical results](evaluation/historical_benchmark.json).

### C. Threshold calibration

Original authored positives split by topic; 12 authored positives and 12 separately authored negatives per development/held-out split. Threshold selected on development only, then evaluated on held-out cases. Cosine score is not a probability.

| Held-out stress test | Existing cutoff 0.55 | Experimental cutoff 0.80 |
|---|---:|---:|
| Correct positives accepted | 12/12 | 12/12 |
| Unrelated queries accepted | 7/12 | 0/12 |
| Acceptance precision | 63.16% | 100.00% |

Runtime cutoff remains unchanged; calibration is an experiment, not a deployed safety guarantee. [Full calibration results](evaluation/threshold_calibration.json). [Methods and failure cases](EVALUATION.md).

## Scale and adoption

At 2,048 float32 dimensions, raw storage is 8.192 GB per million unique vectors; at 512 dimensions it is projected at 2.048 GB (quality at reduced dimensions not tested). The measured 1,000-record benchmark supports a small pilot, not national throughput. Path to scale: authorised ingestion, stable reviewed groups, async batching/caching, regional partitions, pgvector/FAISS HNSW candidates, exact verification, tenant security and auditability. [Cost assumptions and 1k–10M projections](SCALABILITY.md).

Start with an FPO or agricultural extension partner and independent bilingual agronomist labels. Measure triage time, false merges, investigation closure and operating cost before commercialization. ICAR's KCC-CHAKSHU already analyses helpline data; our contribution is a lightweight multilingual **report-to-investigation workflow** for smaller organisations, not a claim to be the first agricultural analytics system. No adoption or government partnership claimed.

## Data, credits and safeguards

20 historical seed reports from the publicly listed KCC mirror; historical benchmark from the same 100k-row source. Government-origin data and mirror attribution/rights caveats in [DATA_SOURCES.md](DATA_SOURCES.md). Public historical benchmark results contain hashed IDs, coarse labels and scores, not raw farmer text. Authored corpus and test queries are separate. Redaction is partial; no sensitive data should be entered or sent without permission. Raw downloads, databases, embeddings and secrets remain local. Python (PSF), NumPy (BSD-3-Clause), original browser code; optional python-pptx (MIT) and Playwright (Apache-2.0). AI coding assistance was used; the event permits it.

## Testing and post-event use

```sh
cd src
python -m unittest discover -s tests -v
python tests/http_check.py
```

24 unit tests and isolated local HTTP integration passed on the reconstructed codebase at the 2.1 documentation pass; live inference was measured previously on the participant computer. The local server binds to loopback, validates request origins, token-protects mutations and escapes CSV output. Not a public multi-user service. See [AUDIT.md](AUDIT.md).

After event access ends, use the public replay, saved local evaluation and keyword baseline. New semantic inference requires the same official Param 2 weights/API; self-hosting is documented by [BharatGen](https://bharatgen.com/blogs/introducing-param-2-embedding-model/), but not deployed here. Configure `.env.example` privately for a loopback self-host server, `PARAM_PROFILE=selfhost`, supported dimensions and official model alias. GPU, model revision and licensing must be validated. Never substitute another model.

## Repository guide

| Location | Purpose |
|---|---|
| `src/` | App, browser UI, Param adapter, evaluation and tests |
| `evaluation/` | Original detailed evidence, test corpora, historical benchmark, calibration, logs |
| `docs/` | Credential-free recorded evidence explorer (GitHub Pages) |
| `extra/` | Judge deck, interface captures, test reports |
| [DEMO.md](DEMO.md) · [PITCH.md](PITCH.md) | Jury walkthrough and Q&A |
| [SUBMISSION.md](SUBMISSION.md) | Current form-ready project text |

Sources: [KCC government catalogue](https://data.gov.in/catalog/district-wise-and-month-wise-queries-farmers-kisan-call-centre-kcc), [ICAR–IASRI 2022 newsletter](https://www.iasri.res.in/uploads/Revised/IASRI%20July-September%202022.pdf), [ICAR 2023–24 annual report](https://icar.gov.in/sites/default/files/2025-04/ICAR%20Annual%20Report%202023-24-english.pdf#page=153), [KCC mirror](https://huggingface.co/datasets/skylord/KCC-Sample-Dataset-100k), [Param model](https://bharatgen.com/models/text/param-2-embedding/), [Embeddathon rules](https://bharatgen.com/events/embeddathon/).
