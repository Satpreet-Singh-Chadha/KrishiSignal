"""Local operator console; no external services except configured Param endpoint."""
import argparse,csv,datetime as dt,io,json,logging,os,re,secrets,threading,time,urllib.parse
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import config as c,store,engine
from embeddings import Param,ModelError
TOKEN=secrets.token_urlsafe(32)
# serialize heavy requests to protect API quota and local DB; reads use independent connections
LOCK=threading.RLock();DATASETS={'scenario','historical','imported'};MAX_ROWS=5000
class Handler(BaseHTTPRequestHandler):
    server_version='KrishiSignal/1.0';sys_version=''
    def log_message(self,fmt,*args): logging.info('%s %s',self.command,self.path.split('?')[0])
    def send(self,status,body,ctype='application/json; charset=utf-8',extra=None):
        if not isinstance(body,bytes):body=json.dumps(body,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(status);self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        for k,v in (extra or {}).items():self.send_header(k,v)
        self.end_headers();self.wfile.write(body)
    def origin_ok(self):
        host=self.headers.get('Host','');return self.headers.get('Sec-Fetch-Site','') not in ('cross-site','same-site') and host.split(':')[0] in ('localhost','127.0.0.1') and (not self.headers.get('Origin') or self.headers['Origin']==f'http://{host}')
    def body(self):
        if self.headers.get('X-Krishi-Token')!=TOKEN:raise PermissionError('Missing session token.')
        if not self.headers.get('Content-Type','').startswith('application/json'):raise ValueError('JSON required.')
        n=int(self.headers.get('Content-Length',0));
        if not 1<=n<=5_000_000:raise ValueError('Invalid request size (maximum 5 MB).')
        obj=json.loads(self.rfile.read(n));
        if not isinstance(obj,dict):raise ValueError('JSON object required.')
        return obj
    def dispatch(self,method):
        if not self.origin_ok(): return self.send(403,{'error':'Local access only.'})
        u=urllib.parse.urlsplit(self.path);path=u.path;q={k:v[0] for k,v in urllib.parse.parse_qs(u.query).items()}
        if method=='GET' and path in ('/','/app.js','/style.css'):
            name={'/':'index.html','/app.js':'app.js','/style.css':'style.css'}[path];typ={'/':'text/html; charset=utf-8','/app.js':'text/javascript; charset=utf-8','/style.css':'text/css; charset=utf-8'}[path]
            return self.send(200,(c.ROOT/'static'/name).read_bytes(),typ)
        db=store.connect()
        try:
            if method=='GET' and path=='/api/status':
                totals={x[0]:x[1] for x in db.execute('SELECT dataset,count(*) FROM reports GROUP BY dataset')};return self.send(200,{'configured':Param(db).configured,'dimensions':c.DIM,'token':TOKEN,'totals':totals,'threshold':c.THRESHOLD})
            if method=='GET' and path=='/api/facets':
                dataset=q.get('dataset','scenario')
                if dataset not in DATASETS:raise ValueError('Invalid dataset.')
                return self.send(200,{'states':[x[0] for x in db.execute('SELECT DISTINCT state FROM reports WHERE dataset=? ORDER BY state',(dataset,))],'crops':[x[0] for x in db.execute('SELECT DISTINCT crop FROM reports WHERE dataset=? ORDER BY crop',(dataset,))]})
            if method=='GET' and path=='/api/evaluation/corpus':
                def rows(name):
                    with (c.EVAL_DIR/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
                return self.send(200,{'corpus':rows('corpus.csv'),'queries':rows('queries.csv')})
            if method=='GET' and path=='/api/evaluation':
                p=c.EVAL_DIR/'evaluation.json';return self.send(200,json.loads(p.read_text(encoding='utf-8')) if p.exists() else {'status':'not run'})
            if method=='GET' and path in ('/api/dashboard','/api/search','/api/export'):
                dataset=q.get('dataset','scenario');mode=q.get('mode','lexical');state=q.get('state','');crop=q.get('crop','');
                if dataset not in DATASETS or mode not in ('lexical','param'):raise ValueError('Invalid dataset or engine.')
                count=db.execute('SELECT count(*) FROM reports WHERE dataset=? AND (?=\'\' OR state=?) AND (?=\'\' OR crop=?)',(dataset,state,state,crop,crop)).fetchone()[0]
                if count>MAX_ROWS: raise ValueError('Scope exceeds 5,000 reports. Select a state and/or crop to analyse a smaller slice.')
                rows=store.reports(db,dataset,state,crop,MAX_ROWS);start=time.monotonic()
                if path=='/api/search':
                    query=store.redact(store.clean(q.get('q'),1500));
                    if len(query)<3:raise ValueError('Enter a query of at least three characters.')
                    with LOCK: hits=engine.search(db,rows,query,mode)
                    return self.send(200,{'hits':hits,'mode':mode,'elapsed_ms':round((time.monotonic()-start)*1000,2),'scope':len(rows)})
                with LOCK: groups=engine.clusters(db,rows,mode)
                if path=='/api/export':
                    out=io.StringIO();w=csv.writer(out);w.writerow(['group','representative','state','crop','reports','recent_7_days','previous_7_days','signal','status','owner','note']);
                    def safe(x):return "'"+x if isinstance(x,str) and x.startswith(('=','+','-','@','\t','\r')) else x
                    for g in groups:w.writerow([safe(x) for x in [g['id'],g['title'],g['state'],g['crop'],g['count'],g['recent'],g['previous'],g['signal'],g['action']['status'],g['action']['owner'],g['action']['note']]])
                    return self.send(200,out.getvalue().encode('utf-8-sig'),'text/csv; charset=utf-8',{'Content-Disposition':'attachment; filename="krishisignal-groups.csv"'})
                states=[x[0] for x in db.execute('SELECT DISTINCT state FROM reports WHERE dataset=? ORDER BY state',(dataset,))];crops=[x[0] for x in db.execute('SELECT DISTINCT crop FROM reports WHERE dataset=? ORDER BY crop',(dataset,))]
                return self.send(200,{'dataset':dataset,'mode':mode,'groups':groups,'count':len(rows),'states':states,'crops':crops,'districts':len(set((r['state'],r['district']) for r in rows)),'reference':max((r['date'] for r in rows),default=None),'elapsed_ms':round((time.monotonic()-start)*1000,2)})
            if method=='POST' and path=='/api/report':
                b=self.body();dataset=b.get('dataset','scenario');
                if dataset not in ('scenario','imported'):raise ValueError('New reports belong to scenario or imported data, never historical excerpt.')
                rid,added=store.insert(db,b,dataset,'Local operator entry — unverified');db.commit();return self.send(201 if added else 200,{'id':rid,'added':added})
            if method=='POST' and path=='/api/action':
                b=self.body();gid=b.get('id','');status=b.get('status','');
                if not isinstance(gid,str) or not re.fullmatch('[a-f0-9]{20}',gid) or status not in ('Open','Assigned','Investigating','Closed'):raise ValueError('Invalid action.')
                owner=store.redact(store.clean(b.get('owner'),80));note=store.redact(store.clean(b.get('note'),500));db.execute('INSERT OR REPLACE INTO actions VALUES (?,?,?,?,?)',(gid,status,owner,note,dt.datetime.now(dt.timezone.utc).isoformat()));db.commit();return self.send(200,{'saved':True})
            if method=='POST' and path=='/api/import':
                b=self.body();text=b.get('csv','');
                if not isinstance(text,str):raise ValueError('CSV text required.')
                reader=csv.DictReader(io.StringIO(text));added=bad=dups=0
                for row in reader:
                    try:_,ok=store.insert(db,row,'imported','Operator-provided CSV — provenance not verified');added+=int(ok);dups+=int(not ok)
                    except (ValueError,TypeError,AttributeError):bad+=1
                db.commit();return self.send(200,{'inserted':added,'invalid':bad,'duplicates':dups})
            return self.send(404,{'error':'Not found.'})
        finally:db.close()
    def run_method(self,method):
        try:self.dispatch(method)
        except PermissionError as e:self.send(403,{'error':str(e)})
        except ModelError as e:self.send(503,{'error':str(e),'model_unavailable':True})
        except (ValueError,TypeError,KeyError,AttributeError) as e:self.send(400,{'error':'Invalid request: '+str(e)[:200]})
        except BrokenPipeError:pass
        except Exception:logging.exception('Internal error');self.send(500,{'error':'Unexpected server error. See local logs.'})
    def do_GET(self):self.run_method('GET')
    def do_POST(self):self.run_method('POST')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8765);args=parser.parse_args();logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s');db=store.connect();store.seed(db);db.close();print(f'KrishiSignal running at http://127.0.0.1:{args.port}',flush=True);ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
if __name__=='__main__':main()
