# Submission audit — 2.1 documentation pass, 17 Dec 2026

| Check | Evidence / status |
|---|---|
| Official rules | Event page confirms 9 PM IST deadline, public repository, README, evaluation, single model and team-lead-only submission |
| Repository baseline | 2.0 commit `899a64e` and published original detailed evaluation / evidence audit inspected; live root listing may be stale in browser tool |
| Public demo | GitHub Pages deployment previously verified; participant confirms public URL opens |
| Code and runtime model | Original and upgrade source reviewed; only Param 2 inference adapter, explicit deterministic baseline. 2.1 does not change runtime source |
| Original experiment | Participant's actual live run; prior published evidence audit verified ranking arithmetic and pair counts; no new inference in 2.1 |
| Historical experiment | Original uploaded JSON; per-query rankings/label agreement and macro metrics independently recomputed in 2.1 |
| Threshold experiment | Original uploaded JSON; development and held-out acceptance counts recomputed from recorded scores in 2.1 |
| Regression | 24/24 unit tests and isolated local HTTP integration rerun on reconstructed codebase from supplied archives |
| Earlier browser checks | Existing logs retained; desktop/mobile demo DOM interaction tested earlier; no new browser E2E run of public deployment |
| Security | No credentials or private data added by patch; existing `.gitignore` excludes `.env`, raw, runtime/cache/database files; entire Git history not independently scanned |
| Evidence retention | No evaluation JSON/CSV, code, raw data, runtime database or GitHub Pages file replaced by this patch |
| Licensing and privacy | Sources, library credits and mirror provenance/reuse caveats documented; no guarantee of anonymization or production permissions |
| Presentation | Refreshed deck includes controlled, historical and threshold results with limitations |
| Submission | Team lead must apply/push 2.1 patch, confirm public links and submit once; no form submitted by development agent |

Original audit: [evaluation/EVIDENCE_AUDIT.md](evaluation/EVIDENCE_AUDIT.md). Test evidence: [extra/submission-polish-tests.txt](extra/submission-polish-tests.txt). The public source tree and full Git history were not exhaustively downloaded here; this is not a blanket certification of every remote file or production readiness.
