"""Import real participant evaluation, verify rankings, and produce a safe public repo ZIP.
No API calls or credentials needed. Never fabricates missing live output.
"""
from pathlib import Path
import argparse,csv,hashlib,json,math,os,re,statistics,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'evaluation'; SRC=ROOT/'src'
METRICS=('recall_at_5','mrr','top1','cross_recall_at_5','cross_mrr','cross_top1')

def read_csv(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def close(a,b):return math.isfinite(float(a)) and abs(float(a)-float(b))<=0.00011

def require(ok,msg):
    if not ok:raise ValueError(msg)

def verify_method(method,docs,queries):
    positives={q['id']:q for q in queries if q['label']!='NONE'}
    detail=method['per_query'];require(len(detail)==len(positives),'Incomplete per-query evidence.')
    require(set(x['query_id'] for x in detail)==set(positives),'Query IDs differ from packaged holdout.')
    out=[]
    for x in detail:
        q=positives[x['query_id']];require(x['language']==q['language'],'Query language mismatch.')
        relevant={i for i,d in docs.items() if d['label']==q['label']}
        cross={i for i in relevant if docs[i]['language']!=q['language']}
        values={}
        for pref,key,rel in [('','ranked',relevant),('cross_','cross_ranked',cross)]:
            rank=x[key];require(isinstance(rank,list) and len(rank)<=5 and len(set(rank))==len(rank) and set(rank)<=set(docs),'Invalid ranked report IDs.')
            if pref:require(all(docs[i]['language']!=q['language'] for i in rank),'Cross-language ranking includes same-language output.')
            values[pref+'recall_at_5']=len(set(rank)&rel)/len(rel)
            values[pref+'mrr']=next((1/(j+1) for j,i in enumerate(rank) if i in rel),0.)
            values[pref+'top1']=int(bool(rank) and rank[0] in rel)
        require(all(close(values[k],x[k]) for k in METRICS),'Per-query metrics do not match returned ranks: '+q['id'])
        out.append(values)
    for k in METRICS:require(close(method[k],statistics.mean(x[k] for x in out)),'Aggregate metric mismatch: '+k)
    pc=method['pair_counts'];tp,fp,fn=(int(pc[k]) for k in ('tp','fp','fn'))
    total=sum(1 for a,d in docs.items() for b,v in docs.items() if a<b and d['label']==v['label'])
    require(min(tp,fp,fn)>=0 and tp+fn==total,'Invalid grouping pair counts.')
    p=tp/(tp+fp) if tp+fp else 0.;r=tp/(tp+fn) if tp+fn else 0.;f=2*p*r/(p+r) if p+r else 0.
    require(all(close(method[k],v) for k,v in [('pair_precision',p),('pair_recall',r),('pair_f1',f)]),'Grouping score arithmetic mismatch.')
    require(method['negative_queries']==3 and 0<=method['negative_with_hits']<=3,'Invalid negative summary.')
    if 'negative_per_query' in method:
        negative_ids={q['id'] for q in queries if q['label']=='NONE'}
        neg=method['negative_per_query'];require(len(neg)==3 and {q['query_id'] for q in neg}==negative_ids,'Invalid negative output IDs.')
        require(sum(bool(q['ranked']) for q in neg)==method['negative_with_hits'],'Negative output mismatch.')
        require(all(set(q['ranked'])<=set(docs) for q in neg),'Unknown negative result ID.')
    return out

def verify(raw,require_live=True,match_reported=True):
    corpus=read_csv(E/'corpus.csv');queries=read_csv(E/'queries.csv');docs={'scenario:'+x['id']:x for x in corpus}
    require(len(docs)==48 and len(queries)==27,'Packaged evaluation corpus changed.')
    require((SRC/'data'/'demo.csv').read_bytes()==(E/'corpus.csv').read_bytes() and (SRC/'data'/'eval.csv').read_bytes()==(E/'queries.csv').read_bytes(),'Runtime and published datasets differ.')
    require(raw['corpus_size']==48 and raw['positive_queries']==24 and raw['negative_queries']==3,'Source run has a different corpus size.')
    verify_method(raw['lexical'],docs,queries)
    if require_live:
        require(raw.get('param') and raw.get('param_status','').startswith('Measured against configured Param 2 endpoint'),'No original successful live evaluation present.')
        verify_method(raw['param'],docs,queries)
        if match_reported:
            summary=json.loads((E/'reported_live_summary.json').read_text(encoding='utf-8'))
            require(raw['created_utc']==summary['created_utc'],'This is a different run. Use the original successful run, or use --accept-new-run to update evidence (deck remains labelled original run).')
            for mode in ('lexical','param'):
                for k in METRICS+('pair_precision','pair_recall','pair_f1','negative_queries','negative_with_hits','groups'):
                    require(close(raw[mode][k],summary[mode][k]),'Original run differs from terminal report: '+mode+'/'+k)
    return docs,queries

def export_outputs(raw,docs,queries):
    lookup={q['id']:q for q in queries}
    with (E/'returned_reports.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['engine','query_id','query_language','query','query_topic','ranking_type','rank','report_id','report_language','returned_text','same_topic'])
        for mode in ('lexical','param'):
            if not raw.get(mode):continue
            for x in raw[mode]['per_query']+raw[mode].get('negative_per_query',[]):
                q=lookup[x['query_id']]
                for key in ('ranked','cross_ranked'):
                    if key not in x:continue
                    if not x[key]:w.writerow([mode,q['id'],q['language'],q['text'],q['label'],key,'','','','',''])
                    for j,i in enumerate(x[key],1):
                        d=docs[i];w.writerow([mode,q['id'],q['language'],q['text'],q['label'],key,j,i,d['language'],d['text'],int(d['label']==q['label'])])

def clean_env():
    env={k:v for k,v in os.environ.items() if not (k.startswith('PARAM_') or k.startswith('OGD_') or k=='KRISHI_DB')}
    env.update(PARAM_EMBEDDINGS_URL='',PARAM_API_KEY='',PARAM_PROFILE='selfhost',PARAM_DIMENSIONS='512',PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
    return env

def run_checks():
    env=clean_env()
    env['PYTHONPATH']=str(SRC)
    commands=[('unit-tests',[sys.executable,'-m','unittest','discover','-s','tests','-v']),('http-tests',[sys.executable,'tests/http_check.py'])]
    for name,cmd in commands:
        result=subprocess.run(cmd,cwd=SRC,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=90)
        log=result.stdout+result.stderr
        (E/(name+'.txt')).write_text(log,encoding='utf-8')
        require(result.returncode==0,'Failed '+name+'; see evaluation/'+name+'.txt')
        print(name+': PASS',flush=True)

def package(destination):
    allowed_root={'.gitignore','.env.example','.dockerignore','Dockerfile','requirements.txt','README.md','DATA_SOURCES.md','EVALUATION.md','SCALABILITY.md','DEMO.md','PITCH.md','SUBMISSION.md','AUDIT.md','STATUS.md','FINALIZE_WINDOWS.bat','start_windows.bat','start.sh'}
    files=[]
    for f in ROOT.rglob('*'):
        if not f.is_file() or f.is_symlink():continue
        rel=f.relative_to(ROOT);parts=rel.parts
        if any(x in parts for x in ('runtime','raw','__pycache__','.git','.venv','.pytest_cache')):continue
        if len(parts)==1 and f.name not in allowed_root:continue
        if len(parts)>1 and parts[0] not in ('src','evaluation','extra'):continue
        if f.name.startswith('.env') and f.name!='.env.example':continue
        if f.suffix.lower() not in ('.py','.md','.txt','.json','.csv','.html','.css','.js','.png','.pptx','.bat','.sh','.example') and f.name not in ('Dockerfile','.gitignore','.dockerignore'):continue
        # No secret-shaped tokens in any text file, including nested slide XML.
        token=re.compile(rb'(?i)\bsk-[A-Za-z0-9_-]{10,}')
        key=os.environ.get('PARAM_API_KEY','').encode()
        data=f.read_bytes()
        chunks=[data]
        if f.suffix=='.pptx':
            with zipfile.ZipFile(f) as z:chunks.extend(z.read(i) for i in z.namelist() if i.endswith(('.xml','.rels')))
        require(not any(token.search(x) or (len(key)>=10 and key in x) for x in chunks),'Potential API credential in '+str(rel))
        files.append(f)
    require(all((ROOT/x) in files for x in ('README.md','.env.example','.gitignore','requirements.txt','src/app.py','evaluation/evaluation.json','evaluation/returned_reports.csv')),'Missing required repository files.')
    with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
        for f in sorted(files):z.write(f,f.relative_to(ROOT))
    with zipfile.ZipFile(destination) as z:require(z.testzip() is None,'ZIP integrity failed.')
    print('Repository archive verified:',destination,'('+str(len(files))+' files)',flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,help='Original live evaluation.json or original project directory');p.add_argument('--accept-new-run',action='store_true');args=p.parse_args()
    source=args.source
    if source is None:
        candidates=[E/'evaluation.json',Path.home()/'Downloads'/'KrishiSignal_Event_Ready'/'KrishiSignal'/'results'/'evaluation.json',ROOT.parent/'KrishiSignal_Event_Ready'/'KrishiSignal'/'results'/'evaluation.json']
        source=next((f for f in candidates if f.is_file() and json.loads(f.read_text(encoding='utf-8')).get('param_status','').startswith('Measured against configured Param 2 endpoint')),None)
    if source is None:raise SystemExit('No original live result found. Run: python src/finalize_submission.py --source "C:\\path\\to\\KrishiSignal\\results\\evaluation.json"')
    if source.is_dir():source=source/'results'/'evaluation.json'
    data=source.read_bytes();raw=json.loads(data.decode('utf-8-sig'));docs,queries=verify(raw,match_reported=not args.accept_new_run)
    # If original runtime input files are available, compare bytes as an additional provenance check.
    old_data=source.parent.parent/'data'
    if old_data.is_dir():
        for file,ref in [('demo.csv','corpus.csv'),('eval.csv','queries.csv')]:
            if (old_data/file).exists():require(read_csv(old_data/file)==read_csv(E/ref),'Original source dataset differs: '+file)
    print('PASS: 48 corpus reports, 27 queries, 24 positive rankings per engine, all aggregate scores and grouping arithmetic.',flush=True)
    (E/'evaluation.json').write_bytes(data)
    export_outputs(raw,docs,queries)
    run_checks()
    p=raw['param'];b=raw['lexical'];sha=hashlib.sha256(data).hexdigest()
    report=f'''# Final evidence audit\n\nOriginal participant-generated evaluation imported without altering its bytes. Run UTC: {raw['created_utc']}. SHA-256: `{sha}`.\n\n- All 24 positive-query rankings for each engine matched known corpus IDs, language and topic labels.\n- All six reported retrieval aggregate metrics recomputed from the returned rankings. Pair precision, recall and F1 recomputed from recorded pair counts; cluster membership itself was not saved by the original evaluator.\n- Negative query outcomes were recorded as totals ({p['negative_with_hits']}/3 Param, {b['negative_with_hits']}/3 lexical). The initial evaluator did not record individual negative rankings; newer runs do.\n- Unit and HTTP integration tests passed on the final repository tree. Logs in this folder.\n- No new live API calls were made by finalization. The original run's measured scores are preserved, not independently rerun.\n- Actual outputs are in `returned_reports.csv`; original result file in `evaluation.json`.\n- Controlled authored examples, no independent agronomist annotation or production deployment.\n'''
    (E/'EVIDENCE_AUDIT.md').write_text(report,encoding='utf-8')
    marker='<!-- EVIDENCE_STATUS -->'
    readme=ROOT/'README.md';text=readme.read_text(encoding='utf-8').split(marker)[0].rstrip()
    readme.write_text(text+'\n\n'+marker+'\n## Final evidence status\n\nOriginal live evaluation imported and arithmetic-checked. See [raw results](evaluation/evaluation.json), [returned reports](evaluation/returned_reports.csv) and [evidence audit](evaluation/EVIDENCE_AUDIT.md). The recorded original live run used the registered event endpoint. Public hosting and competition submission must still be done by the team lead.\n',encoding='utf-8')
    (ROOT/'STATUS.md').write_text('# Status\n\nFinal repository layout, source, original live evaluation evidence, unit tests, HTTP checks and credential-scanned ZIP complete. Publish the ZIP contents to a public GitHub repository and submit the official form. The optional public live demo is not deployed. Original authored-corpus limitations remain.\n',encoding='utf-8')
    package(ROOT.parent/'KrishiSignal_Public_Repository.zip')
    print('READY TO PUBLISH. Extract KrishiSignal_Public_Repository.zip and upload its contents (including dotfiles) to your public GitHub repository. Submit once via the official form.',flush=True)

if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as e:raise SystemExit('Finalization stopped: '+str(e))
