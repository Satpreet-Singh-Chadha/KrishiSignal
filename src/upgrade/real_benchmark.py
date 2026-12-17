"""KCC historical weak-label retrieval benchmark; only Param 2 for inference.
Run from an existing verified KrishiSignal checkout. Original evaluation untouched.
"""
import argparse, collections, csv, datetime as dt, getpass, hashlib, json, os, random, re, statistics, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import config as c, store, engine
from embeddings import Param, ModelError
SOURCE='https://huggingface.co/datasets/skylord/KCC-Sample-Dataset-100k'
URL=SOURCE+'/resolve/main/kcc_sample_combined.jsonl'
SEED=20261217

def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def eligible(row):
    """Conservative filter. Do not include answer text; no direct identifiers or numeric strings."""
    if not isinstance(row,dict): return None
    text=store.clean(row.get('QueryText'),1500)
    if len(text)<12 or len(text)>400 or len(engine.tokens(text))<3: return None
    if re.search(r'\d|@|https?://|\b(?:phone|mobile|aadhaar|aadhar|account|address|name|contact|email|village of)\b',text,re.I): return None
    if store.redact(text)!=text: return None
    label=store.clean(row.get('QueryType'),100);crop=store.clean(row.get('Crop'),100)
    if not label or not crop or label.lower() in ('na','others','other','unknown','null','none') or crop.lower() in ('na','others','other','unknown','null','none'):return None
    try:
        x=dict(row);x['id']=digest(str(row.get('KCCCallID') or json.dumps([row.get('CreatedOn'),row.get('StateName'),row.get('DistrictName'),crop,text],ensure_ascii=False)))[:24];x['text']=text
        norm=store.normalize(x,'imported','KCC public mirror — historical; source provenance not independently reconciled')
    except (ValueError,TypeError,AttributeError):return None
    r=dict(zip(('id','dataset','date','state','district','crop','language','text','source'),norm));r['label']=crop.casefold()+' | '+label.casefold();r['query_type']=label;r['text_key']=' '.join(engine.tokens(text));return r

def read_rows(path):
    with path.open(encoding='utf-8-sig') as f:
        if path.suffix.lower()=='.csv': yield from csv.DictReader(f)
        else:
            for line in f:
                try:yield json.loads(line)
                except ValueError:continue

def make_split(rows,limit=1000,nqueries=100):
    """Deterministic sample, exact normalized text disjoint across partitions; labels not embedded."""
    bytext={};seenids=set();counts=collections.Counter()
    for raw in rows:
        counts['raw_rows']+=1;r=eligible(raw)
        if not r: counts['filtered']+=1;continue
        if r['id'] in seenids:counts['duplicate_id']+=1;continue
        seenids.add(r['id']);key=r['text_key']
        if key in bytext:
            counts['duplicate_text']+=1
            if bytext[key] is not None:
                if bytext[key]['label']!=r['label']:bytext[key]=None
                elif r['id']<bytext[key]['id']:bytext[key]=r
            continue
        bytext[key]=r
    buckets=collections.defaultdict(list)
    for r in bytext.values():
        if r is not None:buckets[r['label']].append(r)
    rng=random.Random(SEED);docs=[];pool=[]
    for label in sorted(buckets):
        group=sorted(buckets[label],key=lambda r:r['id']);rng.shuffle(group)
        if len(group)<6:continue
        nq=max(1,min(10,len(group)//5));pool.extend(group[:nq]);docs.extend(group[nq:])
    rng.shuffle(docs);docs=docs[:limit];represented=collections.Counter(r['label'] for r in docs)
    pool=[q for q in pool if represented[q['label']]>=2];rng.shuffle(pool);queries=pool[:nqueries]
    if not docs or not queries:raise ValueError('Insufficient distinct eligible records and represented crop/query-type labels.')
    assert not ({r['text_key'] for r in docs}&{r['text_key'] for r in queries})
    return docs,queries,dict(counts)

def file_hash(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while chunk:=f.read(1024*1024):h.update(chunk)
    return h.hexdigest()

def download(path):
    path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix('.part')
    print('Downloading public 100k-record KCC mirror (about 55 MB); no API key sent.',flush=True)
    req=urllib.request.Request(URL,headers={'User-Agent':'KrishiSignal-research/2.0'})
    try:
        with urllib.request.urlopen(req,timeout=45) as res,tmp.open('wb') as f:
            total=0
            while chunk:=res.read(1024*1024):
                total+=len(chunk)
                if total>150_000_000:raise ValueError('Unexpected download size')
                f.write(chunk)
        tmp.replace(path)
    finally:
        if tmp.exists():tmp.unlink()

def ranks_metrics(scores,docs,q,k=5):
    # Identical candidate set for both methods. No label/metadata filtering at retrieval time.
    relevant={i for i,r in enumerate(docs) if r['label']==q['label']};order=sorted(range(len(docs)),key=lambda i:(-float(scores[i]),docs[i]['id']))[:k]
    if not relevant:raise ValueError('No relevant label')
    hit=sum(i in relevant for i in order)
    return {'query_id':q['id'],'query_label':q['label'],'relevant_count':len(relevant),'top1':int(order[0] in relevant),'precision_at_5':hit/len(order),'recall_at_5':hit/len(relevant),'mrr_at_5':next((1/(j+1) for j,i in enumerate(order) if i in relevant),0.),'ranked':[{'id':docs[i]['id'],'label':docs[i]['label'],'score':round(float(scores[i]),6),'same_label':i in relevant} for i in order]}

def summarize(rows):
    return {k:round(statistics.mean(r[k] for r in rows),5) for k in ('top1','precision_at_5','recall_at_5','mrr_at_5')}

def run(args):
    path=Path(args.file) if args.file else c.REPO/'raw'/'kcc_sample_combined.jsonl'
    if not path.exists() and not args.file:download(path)
    docs,queries,counts=make_split(read_rows(path),args.records,args.queries)
    print(f'Historical benchmark: {len(docs)} reference documents, {len(queries)} held-out queries; {len(set(r["label"] for r in docs))} crop/query-type labels.',flush=True)
    out={'source':SOURCE if not args.file else 'Operator-supplied file; provenance not independently verified','source_sha256':file_hash(path),'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'seed':SEED,'corpus_size':len(docs),'query_count':len(queries),'label_count':len(set(r['label'] for r in docs)),'state_count':len(set(r['state'] for r in docs)),'date_range':[min(r['date'] for r in docs),max(r['date'] for r in docs)],'preprocessing':counts,'note':'Historical source-derived queries; crop + existing QueryType is weak relevance proxy, NOT true semantic equivalence or verified incident labels. Exact normalized text and IDs disjoint. No language claims. Filter excludes direct numerical identifiers and obvious privacy markers; residual risk remains. Public evidence contains hashed source IDs and category labels, not raw text. No other AI models.'}
    bm=engine.BM25([r['text'] for r in docs]);lex=[];t=[]
    for q in queries:
        start=time.perf_counter();lex.append(ranks_metrics(bm.score(q['text']),docs,q));t.append((time.perf_counter()-start)*1000)
    out['lexical']={**summarize(lex),'median_local_ms':round(statistics.median(t),3),'per_query':lex};out['param']=None;out['param_status']='Not run';dest=c.EVAL_DIR/'historical_benchmark.json'
    def save():
        dest.parent.mkdir(exist_ok=True);tmp=dest.with_suffix('.tmp');tmp.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');tmp.replace(dest)
    save();print('BM25:',summarize(lex),flush=True)
    if not args.live:return out
    c.ENDPOINT=c.EVENT_URL;c.PROFILE='event';c.MODEL='param2-embedding';c.BATCH=1;c.DIM=2048;c.KEY=(os.environ.get('PARAM_API_KEY') or getpass.getpass('BharatGen key (hidden): ')).strip()
    if not c.KEY:raise ValueError('API key required')
    db=store.connect();model=Param(db);start=time.monotonic();deadline=start+args.minutes*60
    try:
        c.DIM=model._call(['Namaste from Param Embedding'],'',probe=True).shape[1];print('Live Param 2 dimensions:',c.DIM,flush=True)
        def encode(items,label):
            result=[]
            for i,r in enumerate(items):
                if time.monotonic()>deadline:raise ModelError('Configured run time budget reached. Existing successful embeddings are cached; rerun with same sample to resume.')
                result.append(model.encode([r['text']])[0]);
                if (i+1)%25==0 or i+1==len(items):print(f'{label}: {i+1}/{len(items)}',flush=True)
            return np.stack(result)
        a=encode(docs,'Index');qv=encode(queries,'Held-out queries');p=[];ts=[]
        for q,v in zip(queries,qv):
            tick=time.perf_counter();p.append(ranks_metrics(a@v,docs,q));ts.append((time.perf_counter()-tick)*1000)
        # Same number of ranked candidates, report actual matrix bytes and precomputed local retrieval latency.
        out['param']={**summarize(p),'median_local_ms':round(statistics.median(ts),3),'p95_local_ms':round(float(np.percentile(ts,95)),3),'dimensions':int(a.shape[1]),'matrix_bytes':a.nbytes,'index_and_query_wall_seconds':round(time.monotonic()-start,2),'per_query':p};out['param_status']='Measured via configured official event endpoint (cache may include earlier real runs)';save();print('Param 2:',summarize(p),flush=True)
        if args.import_local:
            # Store only cleaned public query text, no answer, no published DB.
            for r in docs:
                row={k:r[k] for k in ('id','date','state','district','crop','language','text')};row['id']=row['id'].split(':',1)[1];store.insert(db,row,'imported',r['source'])
            db.commit();print('Historical corpus added to the local Imported dataset; runtime DB remains ignored.',flush=True)
    except ModelError as e:out['param_status']='Incomplete: '+str(e);save();raise
    finally:db.close()
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--file',help='Optional local authorized KCC CSV or JSONL');p.add_argument('--records',type=int,default=1000);p.add_argument('--queries',type=int,default=100);p.add_argument('--minutes',type=int,default=75);p.add_argument('--live',action='store_true');p.add_argument('--import-local',action='store_true');a=p.parse_args()
    if not 20<=a.records<=5000 or not 1<=a.queries<=500 or not 1<=a.minutes<=180: p.error('records 20–5000; queries 1–500; minutes 1–180')
    try:run(a)
    except (ModelError,ValueError,OSError) as e:raise SystemExit('Historical benchmark incomplete: '+str(e)) from None
if __name__=='__main__':main()
