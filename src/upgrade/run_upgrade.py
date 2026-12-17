"""One-command upgrade. Builds replay first, then optional live experiments.
Does not publish, overwrite the original evaluation, or store any secret.
"""
import argparse, getpass, json, os, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; E=ROOT/'evaluation';HERE=Path(__file__).resolve().parent

def command(file,*args,env=None):
    return subprocess.run([sys.executable,str(HERE/file),*args],cwd=ROOT,env=env).returncode

def update_readme():
    lines=['## KrishiSignal 2.0 — evidence and judge demo','', 'The original 48-report, 27-query controlled evaluation is retained unchanged. [Recorded evidence explorer](docs/index.html) replays the original real model outputs; it is not live inference.','', '[Additional evaluation methodology](UPGRADE_EVIDENCE.md).']
    path=E/'historical_benchmark.json'
    if path.exists():
        r=json.loads(path.read_text(encoding='utf-8'))
        lines+=['',f"Historical weak-label benchmark: **{r['corpus_size']} reference reports, {r['query_count']} held-out queries**, {r['label_count']} crop/query-type categories. Relevance is a weak proxy from source metadata, not confirmed identical incidents."]
        if r.get('param'):
            lines+=['','| Metric | BM25 | Param 2 |','|---|---:|---:|']
            for k,label in [('top1','Top-1 same crop/query type'),('precision_at_5','Precision@5'),('recall_at_5','Recall@5'),('mrr_at_5','MRR@5')]:lines.append(f"| {label} | {r['lexical'][k]:.2%} | {r['param'][k]:.2%} |")
            lines+=['',f"Actual cached matrix: {r['param']['dimensions']} dimensions, {r['param']['matrix_bytes']:,} bytes; local retrieval p95 {r['param']['p95_local_ms']:.3f} ms (excludes API and cache creation)."]
        else:lines+=['','Param 2 historical benchmark not completed; only lexical results are available.']
        lines+=['','[Historical benchmark results and ranked IDs](evaluation/historical_benchmark.json).']
    path=E/'threshold_calibration.json'
    if path.exists():
        r=json.loads(path.read_text(encoding='utf-8'));a=r['heldout_default'];b=r['heldout_chosen'];lines+=['',f"Threshold experiment (authored held-out stress cases): default {a['threshold']:.2f} vs development-selected {b['threshold']:.3f}. False accept rate {a['false_accept_rate']:.2%} vs {b['false_accept_rate']:.2%}; positive success {a['positive_success']:.2%} vs {b['positive_success']:.2%}. Production threshold remains unchanged. [Detailed experiment](evaluation/threshold_calibration.json)."]
    lines+=['','Additional model-call inventory: `src/upgrade/calibrate.py` uses a Param probe, corpus embeddings and authored query embeddings. `src/upgrade/real_benchmark.py` uses a Param probe, one event scalar call per uncached eligible historical query/document; SQLite caches reuse. All ranking, cutoff calibration, metrics and replay are deterministic; no other model.','', 'The KCC mirror is [skylord/KCC-Sample-Dataset-100k](https://huggingface.co/datasets/skylord/KCC-Sample-Dataset-100k) (declared Apache-2.0; government data provenance not independently reconciled). Raw source and SQLite cache are not published.','', 'GitHub Pages can serve `docs/index.html` without a backend or API key. For the optional demo URL, verify the actual published page opens publicly.']
    readme=ROOT/'README.md';s=readme.read_text(encoding='utf-8');begin='<!-- KS-UPGRADE-START -->';end='<!-- KS-UPGRADE-END -->';block=begin+'\n'+'\n'.join(lines)+'\n'+end
    if begin in s:s=s[:s.index(begin)]+block+s[s.index(end)+len(end):]
    else:
        # insert after title for immediate judge visibility, preserve original disclosures.
        i=s.find('\n');s=s[:i+1]+'\n'+block+'\n\n'+s[i+1:]
    readme.write_text(s,encoding='utf-8')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--demo-only',action='store_true');p.add_argument('--records',type=int,default=1000);p.add_argument('--queries',type=int,default=100);p.add_argument('--minutes',type=int,default=75);p.add_argument('--file');p.add_argument('--skip-calibration',action='store_true');a=p.parse_args()
    if command('build_demo.py'):raise SystemExit('Original detailed evaluation required. Keep current repository unchanged; run on the published checkout with evaluation/evaluation.json.')
    # Build and document recorded demo even if optional live work is interrupted.
    update_readme()
    if a.demo_only:return
    key=(os.environ.get('PARAM_API_KEY') or getpass.getpass('BharatGen API key (hidden; press Enter after paste): ')).strip()
    if not key:raise SystemExit('No key entered; recorded demo is already built.')
    env=dict(os.environ,PARAM_API_KEY=key,PYTHONUTF8='1');key=None
    try:
        if not a.skip_calibration:
            print('=== Authored threshold stress test ===',flush=True);command('calibrate.py',env=env);update_readme()
        print('=== Historical weak-label benchmark ===',flush=True)
        cmd=['--live','--import-local','--records',str(a.records),'--queries',str(a.queries),'--minutes',str(a.minutes)]
        if a.file:cmd+=['--file',a.file]
        command('real_benchmark.py',*cmd,env=env);update_readme()
    finally:env.pop('PARAM_API_KEY',None)
    print('Upgrade attempt finished. Review actual result files and git Changes before committing. Original evidence retained. Raw data, runtime database and API key must remain private.',flush=True)
if __name__=='__main__':main()
