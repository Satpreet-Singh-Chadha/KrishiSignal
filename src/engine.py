"""Deterministic operations on model vectors; lexical baseline is explicit, never automatic."""
import collections,datetime as dt,hashlib,math,time,unicodedata
import numpy as np
from embeddings import Param,ModelError
import config as c

def tokens(s):
    out=[]; word=''
    for ch in unicodedata.normalize('NFC',s.casefold()):
        if ch.isalnum() or (word and unicodedata.category(ch).startswith('M')): word+=ch
        elif word: out.append(word);word=''
    if word:out.append(word)
    return out

def jaccard(a,b): return len(a&b)/len(a|b) if a|b else 0.

class BM25:
    def __init__(self,docs):
        self.terms=[collections.Counter(tokens(x)) for x in docs];self.length=[sum(x.values()) for x in self.terms]; self.avg=sum(self.length)/max(1,len(docs)) or 1
        self.df=collections.Counter(t for row in self.terms for t in row)
    def score(self,query):
        q=set(tokens(query)); n=len(self.terms); k=1.5;b=.75
        return [sum(math.log(1+(n-self.df[t]+.5)/(self.df[t]+.5))*freq*(k+1)/(freq+k*(1-b+b*length/self.avg)) for t in q if (freq:=row.get(t,0))) for row,length in zip(self.terms,self.length)]

def vectors(db,rows): return Param(db).encode([r['text'] for r in rows])

def search(db,rows,query,mode='lexical',k=10):
    if not rows:return []
    if mode=='param':
        a=vectors(db,rows); q=Param(db).encode([query],c.QUERY_INSTRUCTION,cache=False)[0];scores=a@q;minimum=c.MIN_SCORE # uncalibrated operator cutoff, not probability
    elif mode=='lexical':scores=BM25([r['text'] for r in rows]).score(query);minimum=0.0
    else:raise ValueError('Invalid mode.')
    ranking=sorted(range(len(rows)),key=lambda i:(-float(scores[i]),rows[i]['id']))[:k]
    return [dict(rows[i],score=round(float(scores[i]),5)) for i in ranking if float(scores[i])>minimum]

def clusters(db,rows,mode='lexical',threshold=None):
    """Bounded 14-day, same-state/crop leader clustering, deterministic chronological order.
    Vectors are normalized. Exact comparisons over a small candidate set. No labels used.
    """
    if mode not in ('lexical','param'):raise ValueError('Invalid mode.')
    if not rows:return []
    threshold=threshold if threshold is not None else (c.THRESHOLD if mode=='param' else .40)
    if not 0<threshold<=1:raise ValueError('Threshold must be 0–1.')
    rows=sorted(rows,key=lambda r:(r['date'],r['id'])); a=vectors(db,rows) if mode=='param' else [set(tokens(r['text'])) for r in rows]
    buckets=collections.defaultdict(list);groups=[]
    for i,r in enumerate(rows):
        day=dt.date.fromisoformat(r['date']);key=(r['state'],r['crop']); active=[g for g in buckets[key] if (day-g['first']).days<=13];buckets[key]=active
        best=None;best_score=-1
        if active and mode=='param':
            sims=a[[g['index'] for g in active]]@a[i]; j=int(np.argmax(sims));best=active[j];best_score=float(sims[j])
        elif active:
            for g in active:
                score=jaccard(a[i],a[g['index']]);
                if score>best_score:best,best_score=g,score
        if best is not None and best_score>=threshold:
            best['members'].append(dict(r,similarity=round(best_score,4)))
        else:
            g={'index':i,'first':day,'members':[dict(r,similarity=None)]};groups.append(g);buckets[key].append(g)
    reference=dt.date.fromisoformat(max(r['date'] for r in rows));out=[]
    fingerprint=Param(db).fingerprint() if mode=='param' else 'lex-v1'
    actions={x['id']:dict(x) for x in db.execute('SELECT * FROM actions')}
    for g in groups:
        members=g['members'];r=members[0]; recent=sum(0<=(reference-dt.date.fromisoformat(m['date'])).days<7 for m in members);previous=sum(7<=(reference-dt.date.fromisoformat(m['date'])).days<14 for m in members)
        districts=collections.Counter(m['district'] for m in members); langs=sorted(set(m['language'] for m in members));
        gid=hashlib.sha256((mode+'|'+str(threshold)+'|'+r['id']+'|'+fingerprint).encode()).hexdigest()[:20]
        score=recent+max(0,recent-previous)+len(districts)
        status='Review recommended' if recent>=3 and recent>=2*max(previous,1) else 'Monitor' if len(members)>=2 else 'Unlinked'
        out.append({'id':gid,'title':r['text'],'state':r['state'],'crop':r['crop'],'first':r['date'],'last':members[-1]['date'],'count':len(members),'recent':recent,'previous':previous,'districts':dict(districts),'languages':langs,'priority':score,'signal':status,'action':actions.get(gid,{'status':'Open','owner':'','note':''}),'members':members})
    return sorted(out,key=lambda g:(-g['priority'],-g['count'],g['id']))
