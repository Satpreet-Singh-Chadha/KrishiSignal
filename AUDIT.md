# Submission audit — 17 Dec 2026

Official checklist: https://bharatgen.com/events/embeddathon/submissions/

| Requirement | Audit result |
|---|---|
| Relevant Indian use case | Implemented agricultural issue grouping and investigation workflow |
| Code in src/ | Complete, including browser frontend, data and tests |
| README | Includes purpose, users, run commands, model-call inventory, results, languages, credits and limitations |
| One model only | Source review: Param embedding adapter and Windows transport; no other AI dependency; deterministic BM25/Jaccard baseline explicitly selected |
| Real inference | Successful participant-run event API smoke test and paired evaluation reported; not independently rerun in build sandbox |
| Evaluation queries and outputs | Queries/corpus included; actual local baseline output included; original participant raw Param outputs imported by finalizer before publication |
| .env.example and .gitignore | Names only; excludes .env, private data and runtime caches |
| Secrets | Credential-pattern scan and ZIP integrity check; never publish actual key or private runtime data |
| Tests | 17 core/evidence tests plus local HTTP workflow tests, logs in evaluation/; desktop/mobile recorded viewer DOM bridge passed (direct navigation/CSP still not tested) |
| Data and software credits | DATA_SOURCES.md and README; historical convenience mirror not independently reconciled with original; authored evaluation clearly separated |
| Feasibility and scale | Measured small synthetic baseline, live small-corpus timings, explicit 5,000-row analysis cap and mathematical projections |
| Presentation | Updated original participant-run aggregates, clear limitations |
| Public repo | Team lead must publish and verify access; no account action performed |
| Form | Text prepared; team lead submits once before 9 PM IST |
| Public demo | Optional, not deployed; recorded evaluation remains viewable locally after key expires |

## Finalization guard
This staging repository cannot be represented as having original per-query Param results until `src/finalize_submission.py` successfully imports the real participant JSON, verifies it and produces `KrishiSignal_Public_Repository.zip`. It does not call the event API or fabricate missing rows. It reruns the local tests and creates a hash-linked evidence audit. The original run did not log per-negative ranked outputs or exact cluster membership. Do not claim independent field validation, national scale performance, or production deployment.

## Reviewer risk notes
Originality is the project-specific operations workflow, not the invention of semantic clustering. Event key is team-only; keep any public demo offline/recorded, or use an authorised self-hosted model. Check event terms for sharing recorded evaluation. Prior chat disclosure of key means rotation should be considered with organiser if supported; do not invalidate access before completing verification. No source code contains the supplied key. Source review is not a penetration test. Larger real-world sample, independent labels, threshold calibration and secure institutional pilot are future work.
