# Evaluation: multilingual retrieval and issue grouping

## Protocol
The original live run was performed by the participant on Windows, 17 December 2026 at 04:28:15 UTC, using the registered Param 2 endpoint. The terminal reported a successful 2,048-dimensional model smoke test and paired evaluation. The original detailed live JSON is published in `evaluation/evaluation.json`; the original evidence audit recomputed retrieval metrics and pair-count arithmetic, not fresh inference.

- Corpus: 48 authored examples, eight topics, six reports per topic, three languages per topic; 24 paraphrases (three per topic) and three unrelated queries. English, Hindi, Marathi, Odia and Kannada. Inputs and expected labels: `evaluation/corpus.csv`, `evaluation/queries.csv`. Same author; no independent validation.
- BM25 (retrieval) and Jaccard (grouping) versus Param 2 normalized cosine. Same fixed corpus and queries, no labels used by the inference or grouping logic. Top-five MRR, top-1 and recall. Recall@5 maximum is 5/6 (83.33%). Cross-language-only rankings exclude same-language documents before truncation; four relevant docs per query. Positive relevance means the same authored topic, not diagnosis.
- Pairwise grouping uses same topic vs same predicted group, with state/crop/time constraints. Jaccard threshold 0.40, cosine 0.78; Param retrieval cutoff >0.55. Thresholds were not validated on independent cases. Negative results are hits passing the cutoff.
- Timing includes local retrieval and, on the first live query, API and initial indexing work. No production latency or direct compute comparison claimed.

| Metric | Lexical | Param 2 |
|---|---:|---:|
| Recall@5 | 0.2917 | 0.7292 |
| MRR@5 | 0.8819 | 1.0000 |
| Top-1 | 0.7917 | 1.0000 |
| Cross-language Recall@5 | 0.0521 | 0.8854 |
| Cross-language MRR@5 | 0.1250 | 0.9722 |
| Cross-language Top-1 | 0.1250 | 0.9583 |
| Pair precision | 1.0000 | 1.0000 |
| Pair recall | 0.0083 | 0.6833 |
| Pair F1 | 0.0165 | 0.8119 |
| Unrelated queries with hits | 0 / 3 | 1 / 3 |
| Groups | 47 | 14 |
| Query median (ms) | 0.268 | 1465.003 |
| Query p95 (ms) | 0.318 | 2147.61 |

## Interpretation and limitations
Param matched the top relevant report for 24/24 positive queries and the cross-language top result for 23/24. Cross-language Recall@5 improved 83.33 percentage points (~17×). Pairwise F1 improved from 1.65% to 81.19%; 68.33% pair recall shows remaining splits. One unrelated query passed the cutoff. The 48-to-14 group reduction is an illustrative workload consolidation, not measured time savings. The corpus is small, authored, not representative of real-world call traffic; historical KCC records are for functional demonstration, not ground truth. Future independent bilingual agricultural labels, threshold calibration on development data, held-out regional/time samples, code-mixed text and real-world hard negatives are needed. Do not generalize these scores to all 22 languages or deployed agricultural systems.

## Inspect and reproduce
`evaluation/reported_live_summary.json` preserves the terminal-reported aggregate data. `evaluation/baseline_build.json` preserves a separate earlier local baseline with per-query rankings. The original finalizer imported the participant’s paired `evaluation.json` unchanged and checked all positive rank IDs, recomputes per-query and aggregate retrieval metrics and checks pair-count arithmetic. It creates `returned_reports.csv` with the original returned text and relevance labels for each positive query. The initial evaluator saved aggregate negative outcomes, not individual negative rankings or cluster membership; do not invent these. A new `--live` run now also records negative rankings, but is not required for the original evidence. The original verification record is `evaluation/EVIDENCE_AUDIT.md`. The in-app recorded viewer never calls the model.

Reproduce if authorised API access remains: `python src/connect_param.py --evaluate`. To rerun just the deterministic baseline without replacing published evidence, back up `evaluation/evaluation.json` first (the evaluation script writes to that path). The source and exact query inputs are included.

## Historical weak-label experiment (17 Dec, 06:49 UTC)

`src/upgrade/real_benchmark.py`: the 100,000-row KCC mirror was processed; 53,350 rows were filtered, 21,321 duplicate texts and 20 duplicate IDs recorded. The fixed seed 20261217 produced 1,000 reference reports and 100 held-out queries (323 labels in the reported sample, 20 states; date range 2009-03-03 to 2025-07-22). Reference and test normalized texts and IDs are disjoint. At least two relevant reference documents per query. Source SHA-256: `41222be2ba8961b89b90696a8216000f93e29342c37283d1f67ef0dd397c946f`. Reference and query labels use source Crop + QueryType only as a weak relevance proxy; no relevance labels are embedded or fed to BM25. No language-specific claims. Numeric/unknown codes and broad labels remain noisy; matching them does not establish semantic equivalence. Raw farmer text is not included in the public results.

| Metric | BM25 | Param 2 |
|---|---:|---:|
| Top-1 crop/query-type agreement | 24.00% | **28.00%** |
| Precision@5 | 14.60% | 16.00% |
| Recall@5 | 14.58% | 16.47% |
| MRR@5 | 30.18% | 34.02% |

Param gained four percentage points in top-1 label agreement. The gain is modest, not evidence of a statistically established improvement or verified incident identification. Both methods returned five IDs per query. The 2.1 numerical audit recalculated per-query Precision@5, Recall@5, MRR and top-1 from the stored ranks and labels, and checked all macro averages. A source label or `same_label` field is not a human agronomic judgment. No model inference or raw-source reconstruction was performed in that audit.

Performance: 2,048 dimensions, 8,192,000 bytes matrix, median local semantic search 1.121 ms and p95 1.514 ms; median local BM25 1.714 ms. Index + query wall time 741.98 seconds (12.37 min), including API/cache/local work. See [historical JSON](evaluation/historical_benchmark.json).

## Threshold stress test (17 Dec, 06:47 UTC)

`src/upgrade/calibrate.py`: original 48 authored reference documents, 24 original positives divided by topic, 24 new authored negatives divided into development and held-out sets. Each split has 12 positives and 12 negatives; positives cover disjoint topics, but share the original corpus. Select a cutoff on development only, then compare on held-out. Domain-adjacent negatives include cotton shirts, household water tanks and onion recipes. All queries search the original corpus. Cosine score is not a probability.

| Held-out stress test | Existing cutoff 0.55 | Experimental cutoff 0.80 |
|---|---:|---:|
| Correct positives accepted | 12/12 | 12/12 |
| Unrelated queries accepted | 7/12 | 0/12 |
| Acceptance precision | 63.16% | 100.00% |

The observed held-out false acceptance rate fell from 58.33% to 0% with all positives retained. This is small-sample evidence, not a guarantee or independent field validation. The production search cutoff stays >0.55; grouping cutoff remains 0.78. A future pilot must validate a deployment threshold on independently labelled real-world positives and hard negatives. The 2.1 audit recomputed acceptance outcomes from all stored cosine scores. [Detailed calibration JSON](evaluation/threshold_calibration.json).

## What remains unproven

Independent multilingual/agronomic labels, representative field traffic, adoption, officer time savings, diagnosis accuracy, national-scale performance, self-hosted throughput and reduced-dimensional quality. The 2.1 release changes documentation only; all original evaluation evidence is preserved.
