"""The sole network/model integration: Param 2 Embedding, OpenAI-style HTTP."""
import hashlib,json,logging,sqlite3,time,urllib.request,urllib.error,urllib.parse,os
import windows_transport
import numpy as np
import config as c
log=logging.getLogger('krishi.model')
class ModelError(Exception): pass
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kw): return None
class Param:
    def __init__(self, db):
        self.db=db
        self.db.execute('CREATE TABLE IF NOT EXISTS embeddings (key TEXT PRIMARY KEY, vector BLOB NOT NULL)')
        self.db.commit()
    @property
    def configured(self): return bool(c.ENDPOINT)
    def fingerprint(self): return f'{c.ENDPOINT}|{c.MODEL}|{c.DIM}|{c.PROFILE}|param2-v2'
    def _cachekey(self,text,instruction):
        return hashlib.sha256(json.dumps([self.fingerprint(),instruction,text],ensure_ascii=False).encode()).hexdigest()
    def _call(self,texts,instruction,probe=False):
        if not self.configured: raise ModelError('Set PARAM_EMBEDDINGS_URL to the exact event endpoint, or start the official local server.')
        u=urllib.parse.urlsplit(c.ENDPOINT)
        if u.username or u.password or u.fragment or u.query or (u.scheme!='https' and not (u.scheme=='http' and u.hostname in ('localhost','127.0.0.1','::1'))): raise ModelError('Use HTTPS or a loopback HTTP server; credentials belong in environment variables.')
        if c.DIM not in (256,512,1024,2048): raise ModelError('Unsupported dimensions.')
        if c.PROFILE=='event':
            if c.ENDPOINT!=c.EVENT_URL and u.hostname not in ('localhost','127.0.0.1','::1'): raise ModelError('Event profile is restricted to the organiser endpoint.')
            if len(texts)!=1 or c.MODEL!='param2-embedding': raise ModelError('Event profile requires one text per request and model param2-embedding.')
            payload={'model':c.MODEL,'input':texts[0]}
        elif c.PROFILE=='selfhost':
            payload={'input':texts,'dimensions':c.DIM}
            if instruction: payload['instruction']=instruction
            if c.MODEL: payload['model']=c.MODEL
        else: raise ModelError('Unknown Param API profile.')
        headers={'Content-Type':'application/json'}
        if c.KEY: headers['Authorization']='Bearer '+c.KEY
        req=urllib.request.Request(c.ENDPOINT,data=json.dumps(payload,ensure_ascii=False).encode(),headers=headers,method='POST')
        for attempt in range(3):
            start=time.monotonic()
            try:
                if os.name == "nt" and c.PROFILE == "event" and c.ENDPOINT == windows_transport.EVENT_URL:
                    body=windows_transport.post(c.ENDPOINT,c.KEY,payload)
                else:
                    with urllib.request.build_opener(NoRedirect()).open(req,timeout=30) as res:
                        body=json.loads(res.read(8_000_000))
                data=sorted(body['data'],key=lambda x:x['index'])
                if [x['index'] for x in data]!=list(range(len(texts))): raise ValueError('wrong indexes')
                a=np.asarray([x['embedding'] for x in data],dtype=np.float32)
                if a.ndim!=2 or a.shape[0]!=len(texts) or a.shape[1] not in (256,512,1024,2048) or (not probe and a.shape[1]!=c.DIM) or not np.isfinite(a).all(): raise ValueError('invalid dimensions or values')
                norms=np.linalg.norm(a,axis=1,keepdims=True)
                if not np.isfinite(norms).all() or (norms<=0).any(): raise ValueError('invalid norms')
                log.info('model=Param2Embedding operation=%s batch=%d duration_ms=%.1f status=ok', 'retrieval_query' if instruction else 'document',len(texts),(time.monotonic()-start)*1000)
                return a/norms
            except urllib.error.HTTPError as e:
                log.warning('Param call failed HTTP %s',e.code)
                if e.code not in (429,500,502,503,504) or attempt==2: raise ModelError(f'Embedding endpoint returned HTTP {e.code}. Check endpoint, authentication and event access.') from None
            except (urllib.error.URLError,TimeoutError):
                if attempt==2: raise ModelError('Embedding endpoint unreachable. Check network and endpoint.') from None
            except (ValueError,TypeError,KeyError,IndexError,OverflowError): raise ModelError('Unexpected embedding response. Check the event API schema and dimensions.') from None
            time.sleep(1+attempt*2)
        raise ModelError('Embedding unavailable.')
    def encode(self,texts,instruction='',cache=True):
        if not texts: return np.empty((0,c.DIM),dtype=np.float32)
        if any(not isinstance(t,str) or not t.strip() or len(t)>1500 for t in texts): raise ModelError('Text must contain 1–1500 characters.')
        if c.PROFILE=='event': instruction='' # exact documented scalar API; no optional instruction
        keys=[self._cachekey(t,instruction) for t in texts]; results={}; missing={}
        for key,t in zip(keys,texts):
            if key in results or key in missing: continue
            row=self.db.execute('SELECT vector FROM embeddings WHERE key=?',(key,)).fetchone() if cache else None
            if row and len(row[0])==4*c.DIM: results[key]=np.frombuffer(row[0],dtype='<f4')
            else: missing[key]=t
        if not 1<=c.BATCH<=64: raise ModelError('Batch size must be between 1 and 64.')
        items=list(missing.items())
        batch_size=1 if c.PROFILE=='event' else c.BATCH
        for i in range(0,len(items),batch_size):
            batch=items[i:i+batch_size]; vectors=self._call([t for _,t in batch],instruction)
            for (key,_),v in zip(batch,vectors):
                results[key]=v
                if cache:self.db.execute('INSERT OR REPLACE INTO embeddings VALUES (?,?)',(key,v.astype('<f4').tobytes()))
            self.db.commit()
        return np.stack([results[k] for k in keys])
