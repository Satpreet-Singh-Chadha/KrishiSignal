"""Evaluate fixed authored holdout queries and pairwise grouping; no other AI model."""
import argparse,collections,csv,itertools,json,statistics,tempfile,time,datetime,sys
from pathlib import Path
import numpy as np
import config as c,store,engine
from embeddings import Param,ModelError

def evaluate(db,docs,labels,queries,mode):
    qstats=[]; negatives=[]; timings=[];neg=0;false_accept=0
    for q in queries:
        start=time.perf_counter();hits=engine.search(db,docs,q['text'],mode,k=len(docs));ms=(time.perf_counter()-start)*1000;timings.append(ms)
        if q['label']=='NONE':
            neg+=1;false_accept+=bool(hits);negatives.append({'query_id':q['id'],'language':q['language'],'ranked':[h['id'] for h in hits[:5]],'scores':[h['score'] for h in hits[:5]],'ms':round(ms,3)});continue
        relevant={r['id'] for r in docs if labels[r['id']]==q['label']};rank=[h['id'] for h in hits[:5]];rr=next((1/(i+1) for i,r in enumerate(rank) if r in relevant),0.);cross_relevant={r['id'] for r in docs if labels[r['id']]==q['label'] and r['language']!=q['language']};cross_rank=[h['id'] for h in hits if h['language']!=q['language']][:5];cross_rr=next((1/(i+1) for i,r in enumerate(cross_rank) if r in cross_relevant),0.);qstats.append({'query_id':q['id'],'language':q['language'],'recall_at_5':len(set(rank)&relevant)/len(relevant),'mrr':rr,'top1':int(bool(rank) and rank[0] in relevant),'cross_recall_at_5':len(set(cross_rank)&cross_relevant)/len(cross_relevant),'cross_mrr':cross_rr,'cross_top1':int(bool(cross_rank) and cross_rank[0] in cross_relevant),'ranked':rank,'cross_ranked':cross_rank,'ms':round(ms,3)})
    gs=engine.clusters(db,docs,mode);pred={m['id']:g['id'] for g in gs for m in g['members']};tp=fp=fn=0
    for a,b in itertools.combinations(labels,2):
        same=labels[a]==labels[b];linked=pred[a]==pred[b];tp+=same and linked;fp+=not same and linked;fn+=same and not linked
    precision=tp/(tp+fp) if tp+fp else 0.;recall=tp/(tp+fn) if tp+fn else 0.;f1=2*precision*recall/(precision+recall) if precision+recall else 0.
    metrics={k:round(statistics.mean(x[k] for x in qstats),4) for k in ['recall_at_5','mrr','top1','cross_recall_at_5','cross_mrr','cross_top1']};bylang={}
    for lang in sorted(set(x['language'] for x in qstats)):
        group=[x for x in qstats if x['language']==lang];bylang[lang]={'n':len(group),**{k:round(statistics.mean(x[k] for x in group),4) for k in ('recall_at_5','mrr','top1','cross_recall_at_5','cross_mrr','cross_top1')}}
    return {**metrics,'pair_precision':round(precision,4),'pair_recall':round(recall,4),'pair_f1':round(f1,4),'pair_counts':{'tp':tp,'fp':fp,'fn':fn},'negative_queries':neg,'negative_with_hits':false_accept,'query_p95_ms':round(float(np.percentile(timings,95)),3),'query_median_ms':round(statistics.median(timings),3),'by_language':bylang,'per_query':qstats,'negative_per_query':negatives,'groups':len(gs)}
def run(live=False):
    rows=list(csv.DictReader(open(c.ROOT/'data'/'demo.csv',encoding='utf-8')));queries=list(csv.DictReader(open(c.ROOT/'data'/'eval.csv',encoding='utf-8')))
    with tempfile.TemporaryDirectory() as tmp:
        db=store.connect(Path(tmp)/'eval.sqlite');labels={}
        for r in rows:
            rid,_=store.insert(db,r,'scenario','Authored evaluation corpus');labels[rid]=r['label']
        db.commit();docs=store.reports(db,'scenario')
        output={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'note':'Controlled authored examples only. 48 documents, 24 held-out paraphrases (3 per topic), 3 unrelated queries. Corpus and queries share author; not independently human validated. Recall@5 maximum is 5/6 = 0.8333. Timing includes local retrieval work; live timing includes HTTP and first-run index creation. Cross-language metrics exclude same-language documents before top-5 selection. Four cross-language relevant reports per query. Scores are not calibrated confidence.','corpus_size':len(docs),'positive_queries':24,'negative_queries':3,'lexical':evaluate(db,docs,labels,queries,'lexical'),'param':None,'param_status':'Not run: event endpoint/credentials and network required.'}
        if live:
            try:output['param']=evaluate(db,docs,labels,queries,'param');output['param_status']='Measured against configured Param 2 endpoint; model identity relies on operator configuration.'
            except ModelError as e:output['param_status']='Not measured: '+str(e)
        db.close()
    path=c.EVAL_DIR/'evaluation.json';path.parent.mkdir(exist_ok=True);path.write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in output.items() if k not in ('lexical','param')},indent=2));print('Lexical:',{k:v for k,v in output['lexical'].items() if isinstance(v,(int,float))});print('Param:',{k:v for k,v in output['param'].items() if isinstance(v,(int,float))} if output['param'] else output['param_status']);return output
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--live',action='store_true');a=p.parse_args();r=run(a.live);sys.exit(1 if a.live and r['param'] is None else 0)
