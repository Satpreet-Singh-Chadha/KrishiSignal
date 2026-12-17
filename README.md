# KrishiSignal

<!-- KS-UPGRADE-START -->
## KrishiSignal 2.0 — evidence and judge demo

The original 48-report, 27-query controlled evaluation is retained unchanged. [Recorded evidence explorer](docs/index.html) replays the original real model outputs; it is not live inference.

[Additional evaluation methodology](UPGRADE_EVIDENCE.md).

Historical weak-label benchmark: **1000 reference reports, 100 held-out queries**, 323 crop/query-type categories. Relevance is a weak proxy from source metadata, not confirmed identical incidents.

| Metric | BM25 | Param 2 |
|---|---:|---:|
| Top-1 same crop/query type | 24.00% | 28.00% |
| Precision@5 | 14.60% | 16.00% |
| Recall@5 | 14.58% | 16.47% |
| MRR@5 | 30.18% | 34.02% |

Actual cached matrix: 2048 dimensions, 8,192,000 bytes; local retrieval p95 1.514 ms (excludes API and cache creation).

[Historical benchmark results and ranked IDs](evaluation/historical_benchmark.json).

Threshold experiment (authored held-out stress cases): default 0.55 vs development-selected 0.800. False accept rate 58.33% vs 0.00%; positive success 100.00% vs 100.00%. Production threshold remains unchanged. [Detailed experiment](evaluation/threshold_calibration.json).

Additional model-call inventory: `src/upgrade/calibrate.py` uses a Param probe, corpus embeddings and authored query embeddings. `src/upgrade/real_benchmark.py` uses a Param probe, one event scalar call per uncached eligible historical query/document; SQLite caches reuse. All ranking, cutoff calibration, metrics and replay are deterministic; no other model.

The KCC mirror is [skylord/KCC-Sample-Dataset-100k](https://huggingface.co/datasets/skylord/KCC-Sample-Dataset-100k) (declared Apache-2.0; government data provenance not independently reconciled). Raw source and SQLite cache are not published.

GitHub Pages can serve `docs/index.html` without a backend or API key. For the optional demo URL, verify the actual published page opens publicly.
<!-- KS-UPGRADE-END -->

### Every farmer's concern. One collective signal.

KrishiSignal is a local multilingual operations console for Indian agricultural extension teams. It links related farmer reports using BharatGen Param 2 Embedding, shows the original evidence and regional context, and lets an officer assign and track investigations. It does not generate advice or diagnose crops. Developed for BharatGen Embeddathon 2026 at IIT Bombay.

![Historical KCC workspace, keyword baseline](extra/dashboard.png)
*Actual local interface capture with a historical excerpt and the explicitly selected keyword baseline. Not a live Param result.*

## Why it matters and who uses it

ICAR–IASRI documented over 30 million Kisan Call Centre query-call records in its July–September 2022 newsletter. Each call may contain an important signal, but similar concerns written in different scripts or words can be hard to triage together. Extension officers, FPOs, agricultural universities and helpline supervisors need evidence-linked groups and an accountable response queue, not another farmer chatbot. Related agricultural analytics research already exists; this project's contribution is a lightweight multilingual grouping-to-action workflow, not a claim of first-ever clustering.

Sources: [ICAR–IASRI newsletter](https://www.iasri.res.in/uploads/Revised/IASRI%20July-September%202022.pdf), [Government KCC catalogue](https://data.gov.in/catalog/district-wise-and-month-wise-queries-farmers-kisan-call-centre-kcc), [related AgriTrack research](https://www.nature.com/articles/s41598-026-57248-0). No government endorsement, customer adoption or live institutional integration is claimed.

## Run locally

Requires Python 3.11–3.13 and NumPy. From the repository root:

```sh
python -m pip install -r requirements.txt
python src/app.py
```

Open http://127.0.0.1:8765. Without an API key the app starts in the **explicit keyword baseline**, with historical and authored demonstration workspaces. The Model evaluation page displays saved results and, after original results import, the actual ranked source reports. The recorded viewer is not live inference. It works without a key.

### Live Param mode (registered team only)

```sh
python src/connect_param.py
```

Enter your event key privately at the hidden prompt (input is not echoed). Windows uses the successful PowerShell HTTP transport; non-Windows uses Python HTTP. This probes the event endpoint, detects native dimensions and starts the local app. Keep the window open. The participant's successful Windows run returned 2,048-dimensional vectors. To start a new paired evaluation before launch, use `python src/connect_param.py --evaluate` (uses API quota). Never share the event key or proxy it through a public demo. The original evaluation does not need to be rerun for packaging.

For a self-hosted server, copy `.env.example` to `.env` privately and set the loopback URL, `PARAM_PROFILE=selfhost`, `PARAM_DIMENSIONS=512`, `PARAM_BATCH_SIZE=16` and the official model alias if the server requires it. `PARAM_API_KEY` is optional for a local unauthenticated model server. The event client defaults to the exact organiser-provided endpoint and scalar model alias when launched through `connect_param.py`.

### User workflow

1. Choose the **Illustrative scenario**, **Historical KCC excerpt**, or a separately imported dataset.
2. Select Param 2 if configured, filter by state and crop, inspect grouped original reports, dates, district coverage and review signals.
3. Search using Hindi, Marathi or another supported script. Results are source reports, not generated text. Switch to the keyword baseline for comparison.
4. Add an authored field report or import authorised CSV. Assign a group for investigation; notes and status persist in SQLite. Export a CSV review queue.
5. Open Model evaluation to compare saved metrics and original recorded ranking outputs.

## Architecture and algorithms

```
CSV / field text -> validation / basic redaction -> SQLite reports
                              |
                  Param 2 embedding adapter (only model)
                              |
           cached, normalized float32 vectors + exact cosine
                              |
       same-state/crop, bounded 14-day leader grouping and search
                              |
             evidence review -> persistent officer actions
```

Python stdlib local HTTP server, NumPy, SQLite WAL and vanilla browser HTML/CSS/JS. Group leaders are chronological; compare only active same-state and exact crop groups, using cosine >= 0.78 (configurable). The representative is a source report, not generated text. Groups are compared within 14 days; district coverage is displayed. Search uses cosine > 0.55; these are initial thresholds, not calibrated confidence. The separate deterministic baseline uses BM25 retrieval and token Jaccard grouping (0.40). There is no silent fallback. Recent versus previous seven-day report volume is a review heuristic relative to the latest date in the selected scope. A group is not a confirmed disease, unique farmer count or true incidence estimate. Group IDs depend on leader and config; backfills can change them. Human review is essential.

## Every model call (complete inventory)

**The only AI model is BharatGen Param 2 Embedding.** `src/embeddings.py` is the sole inference adapter; `src/windows_transport.py` is its Windows transport. No LLM, external translation, other embedding model or AI reranker. NumPy cosine and BM25/Jaccard are ordinary deterministic calculations.

| Call path | Input / purpose | When it runs |
|---|---|---|
| `connect_param.py` | One fixed public greeting | Explicit live connectivity and native dimension probe |
| `smoke_param.py` | Two fixed authored agricultural phrases | Optional live smoke test |
| `engine.vectors` -> `Param.encode` | Normalised, redacted original report texts | Dashboard grouping, export or search, only when Param engine is selected; cached document misses only |
| `engine.search` -> `Param.encode(cache=False)` | One search phrase | Per nonempty Param search; no query cache |
| `evaluate.py --live` | Authored corpus and held-out test query texts | Explicit evaluation, same document and query paths as above |

Event profile: POST to `https://api-3cf4b59f.bharatgen.com/v1/embeddings` with Bearer authentication, content-type JSON, `{"model":"param2-embedding","input":"..."}`. One text per request, no extra dimensions/instruction fields assumed. Official self-host profile supports documented batch inputs, optional `instruction` on query embeddings and configurable dimensions. Both normalize vectors, validate shape/finiteness and retry bounded transient errors; event credentials are restricted to the official remote endpoint. No model call for ingestion alone, lexical mode, trend counting, actions, evidence replay or final packaging. Optional OGD ingestion makes a separate conventional data-download request, not a model call. No secrets in logs, front-end or archive. Model docs: [Param 2](https://bharatgen.com/models/text/param-2-embedding/).

## Measured results — original participant run, 17 Dec 2026

The participant's Windows terminal reported a successful live smoke test (2 × 2,048 vectors; example cosine 0.9124) and the following results. Original run timestamp 04:28:15 UTC. This is a **controlled authored evaluation**, not independent agricultural field accuracy. The original per-query JSON should be imported with the provided finalizer; the displayed aggregate metrics are transcribed from the successful terminal output. The finalizer verifies rank arithmetic and includes the original raw file unchanged.

| Metric | BM25 / Jaccard | Param 2 |
|---|---:|---:|
| Top-1 topic accuracy | 79.17% | 100.00% |
| Recall@5 | 29.17% | 72.92% |
| Cross-language-only top-1 | 12.50% | 95.83% |
| Cross-language-only Recall@5 | 5.21% | 88.54% |
| Pairwise grouping precision | 100.00% | 100.00% |
| Pairwise grouping recall | 0.83% | 68.33% |
| Pairwise grouping F1 | 1.65% | 81.19% |
| Unrelated queries with returned hits | 0 / 3 | 1 / 3 |
| Resulting groups (48 inputs) | 47 | 14 |
| Median retrieval incl. API / first index work | 0.268 ms | 1,465.003 ms |

48 authored reports, 24 positive paraphrases, 3 unrelated queries; eight topics. Same-author evaluation, not independently human validated. Mixed-language Recall@5 is capped at 5/6 (83.33%) because each query has six relevant docs. Cross-language-only rankings exclude same-language docs, leaving four relevant docs. Reported 17× cross-language recall ratio and +83.33 percentage-point improvement are on this corpus only. Grouping reduced 48 reports to 14 groups, not a measured time saving. Negative acceptance and missed merges remain limitations. See [evaluation](EVALUATION.md), [queries](evaluation/queries.csv), [corpus](evaluation/corpus.csv), and [terminal aggregate evidence](evaluation/reported_live_summary.json).

**Languages actually tested:** English, Hindi, Marathi, Odia and Kannada. Other languages supported by the provider are not claimed to have been validated by this project.

## Data and credits

- 20 public historical KCC query records dated 8–9 Dec 2016, from the [skylord/KCC-Sample-Dataset-100k mirror](https://huggingface.co/datasets/skylord/KCC-Sample-Dataset-100k). Government origin, mirror attribution and terms in [DATA_SOURCES.md](DATA_SOURCES.md); not representative or a current feed. Query text only, no historical advice. Mirror provenance not independently reconciled against original export.
- 48 authored fictional reports, 27 authored test queries, five languages, separate from the historical sample. Labels are never used by runtime search or grouping; they are used only for evaluation and recorded output inspection. No independently validated translation quality.
- Original software developed for this entry using AI coding assistance, permitted by the event. Python (PSF), NumPy (BSD-3-Clause); [BharatGen Param 2 model](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B) (Apache 2.0). Third-party data/model licences and service conditions apply. python-pptx is an optional deck-authoring dependency, Playwright/Chromium optional browser-test tools, not runtime AI.

Import an authorised CSV/JSONL from the original data source after privacy/licence review:

```sh
python src/ingest.py file path/to/kcc.csv --source "Government KCC dataset; source resource and download date" --limit 1000
```

The OGD download adapter is documented in `src/ingest.py`; it uses a separate `OGD_API_KEY`, not the event model key. Bulk government download has not been executed here. Data remains scoped by dataset; no full national data ingestion claim. Pattern redaction is partial; do not send personal data without approval.

## Feasibility and scalability

Tested local prototype caps analysis at 5,000 reports per filtered scope. The original mechanical stress test measured 5,000 synthetic rows at ~114 ms lexical grouping and ~41 ms median lexical search; no inference or network in those timings. The original participant run measured ~1.47 s median API-inclusive retrieval on 48 authored docs. At native 2,048 float32 dimensions, one million unique vectors require 8.192 GB raw; projected self-hosted 512 dimensions require 2.048 GB. Quality at smaller dimensions has not been evaluated. Production roadmap: background workers, region/crop/time partitions, ANN candidate retrieval, stable groups, audited review workflows, security and independent evaluation. See [SCALABILITY.md](SCALABILITY.md) for cost assumptions and 1k–10M capacity calculations. No deployed production system or measured national-scale capacity is claimed.

## Testing and security

```sh
cd src
python -m unittest discover -s tests -v
python tests/http_check.py
```

Finalizer reruns tests using no model credentials and verifies evidence. Optional browser tests require Playwright/Chromium; local DOM bridge tests use the actual backend but do not verify direct browser transport/CSP. Local server binds to 127.0.0.1, validates Host/Origin/fetch-site, requires a token for mutations, validates inputs, uses parameterised SQL and safe DOM text, escapes CSV formula prefixes, sets CSP. This is a local prototype, not a publicly exposed service. No database, raw imports, keys or model vector cache should be published. Review event terms before sharing any saved outputs beyond judges. See [AUDIT.md](AUDIT.md).

## After event access expires

Use the saved evaluation viewer and keyword baseline without a key. For new semantic queries, the official Param 2 weights may be self-hosted subject to licence and infrastructure. BharatGen documents an inference container; see [model launch post](https://bharatgen.com/blogs/introducing-param-2-embedding-model/). Example deployment (unverified here; review and pin image/model revisions and remote code first):

```sh
docker run --gpus all -p 127.0.0.1:8000:8000 --entrypoint param2-embedding-serve \
 bharatgenai/vllm-openai-param2-embedding:v0.35.0 \
 --model bharatgenai/Param2-Embedding-1.4B --max-model-len 2048 --trust-remote-code
```

Do not assume API access is extended with the competition deadline. New inference fails explicitly when unavailable; recorded rankings remain labelled as recorded. No substitute model or fake replay.

## Repository map

- `src/`: complete application, frontend, data, ingestion, model transport, tests and evaluation tooling.
- `evaluation/`: inputs, recorded metrics, original raw results after import, returned source text CSV, test logs and mechanical benchmark.
- `extra/`: judge presentation and actual baseline interface screenshots.
- `DEMO.md`, `PITCH.md`, `SUBMISSION.md`: demo, pitch and form-ready answers.
- `.env.example`: names only. `.gitignore`: excludes secrets, private data and caches.

Competition [rules](https://bharatgen.com/events/embeddathon/) and [submission checklist](https://bharatgen.com/events/embeddathon/submissions/), deadline **17 December 2026 at 9 PM IST**. Team lead submits once. Public GitHub repository required; public live demo and slides optional.

<!-- EVIDENCE_STATUS -->
## Final evidence status

Original live evaluation imported and arithmetic-checked. See [raw results](evaluation/evaluation.json), [returned reports](evaluation/returned_reports.csv) and [evidence audit](evaluation/EVIDENCE_AUDIT.md). The recorded original live run used the registered event endpoint. Public hosting and competition submission must still be done by the team lead.
