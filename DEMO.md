# Judge demonstration — KrishiSignal 2.1

**No-install public replay:** https://satpreet-singh-chadha.github.io/KrishiSignal/

This page uses the actual saved model rankings from the controlled experiment and an illustrative browser-local investigation workflow. It does not perform inference or write to the live backend. No key required. The full local app is separate.

## Three-minute walkthrough

| Time | Show | Say |
|---|---|---|
| 0:00–0:25 | Public demo, choose a multilingual test query | Related farmer reports are fragmented across languages; the officer needs evidence and an investigation, not a chatbot. |
| 0:25–0:55 | Toggle cross-language results; compare returned source texts | Actual saved rankings from Param 2 and BM25; 23/24 vs 3/24 cross-language top-1 matches on authored cases. |
| 0:55–1:20 | Demonstrate local-browser investigation action | A human reviews evidence and assigns work. This public action is illustrative; local app persists tasks in SQLite. |
| 1:20–1:50 | If authorised model access remains, show local app with a fictional multilingual report | Choose scenario and Param mode, inspect original reports and assign investigation. If inference unavailable, openly switch to recorded replay or explicit keyword mode. |
| 1:50–2:25 | Evaluation table and historical benchmark | Controlled cross-language Recall@5 5.21% → 88.54%; grouping F1 1.65% → 81.19%. On genuine historical weak labels, top-1 24% → 28% across 100 held-out queries; not incident-level accuracy. |
| 2:25–2:45 | Threshold experiment and scale | 7/12 → 0/12 false accepts, 12/12 positives retained; experimental, not deployed. 1,000 vectors, 1.514 ms local p95, excludes inference. |
| 2:45–3:00 | Architecture and pilot | Single Param 2 model, cache, regional scope, evidence-first workflow, path to self-hosted scale and independent FPO validation. |

## Local application

`python -m pip install -r requirements.txt` then `python src/app.py` for baseline/replay, or `python src/connect_param.py` for authorised live inference. Open `http://127.0.0.1:8765`. Use fictional reports in the demonstration. Do not expose the event key, farmer text or private runtime files. Never call the replay a live AI demo. Do not modify the evidence by rerunning before judging.

## Fallback

If event access has expired, use the public replay and local baseline, show recorded evaluation and explain official self-hosting as the next step. No alternative AI model or simulated live inference.
