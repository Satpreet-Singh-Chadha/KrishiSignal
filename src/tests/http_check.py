"""Actual HTTP smoke/integration test against isolated local SQLite instance."""
import os,sys,tempfile,subprocess,time,json,urllib.request,urllib.error,urllib.parse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
    env=dict(os.environ,KRISHI_DB=str(Path(t)/'http.sqlite'),PARAM_EMBEDDINGS_URL='',PARAM_API_KEY='');p=subprocess.Popen([sys.executable,'app.py','--port','8766'],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    base='http://127.0.0.1:8766';token=''
    def get(path,body=None,headers=None):
        hdr=dict(headers or {});data=None
        if body is not None:hdr.update({'Content-Type':'application/json','X-Krishi-Token':token});data=json.dumps(body,ensure_ascii=False).encode()
        req=urllib.request.Request(base+path,data=data,headers=hdr)
        try:
            with urllib.request.urlopen(req,timeout=5) as r: return r.status,r.read(),r.headers
        except urllib.error.HTTPError as r:return r.code,r.read(),r.headers
    def js(path,body=None):
        code,raw,_=get(path,body);return code,json.loads(raw)
    try:
        for _ in range(50):
            try:code,s=js('/api/status');break
            except Exception:time.sleep(.15)
        assert code==200;token=s['token'];assert s['totals']=={'historical':20,'scenario':48};assert not s['configured'];assert 'PARAM_API_KEY' not in str(s)
        code,html,h=get('/');assert code==200 and b'KrishiSignal' in html and 'Content-Security-Policy' in h
        assert get('/../../.env')[0]==404
        assert get('/api/status',headers={'Host':'evil.example'})[0]==403
        code,d=js('/api/dashboard?dataset=historical');assert code==200 and d['count']==20;g=d['groups'][0];assert g['count']>=2
        assert js('/api/action',{'id':g['id'],'status':'Assigned','owner':'Field team','note':'Verify reports'})[0]==200
        assert js('/api/dashboard?dataset=historical')[1]['groups'][0]['action']['status']=='Assigned'
        assert js('/api/search?dataset=historical&q=weather+report')[1]['hits']
        assert js('/api/dashboard?dataset=scenario&mode=param')[0]==503
        assert js('/api/report',{'date':'bad'})[0]==400
        payload={'dataset':'imported','date':'2026-12-16','state':'Maharashtra','district':'Jalna','crop':'Cotton','language':'mr','text':'कापसाला पाणी कमी आहे'}
        assert js('/api/report',payload)[0]==201;assert not js('/api/report',payload)[1]['added'];assert js('/api/dashboard?dataset=imported')[1]['count']==1
        csv='date,state,district,crop,text\n2026-12-16,Maharashtra,Beed,Cotton,Cotton pest\nbad,foo,foo,foo,foo\n';assert js('/api/import',{'csv':csv})[1]=={'inserted':1,'invalid':1,'duplicates':0};assert js('/api/dashboard?dataset=imported')[1]['count']==2
        assert get('/api/export?dataset=historical')[0]==200;assert b'Assigned' in get('/api/export?dataset=historical')[1];assert 'param' in js('/api/evaluation')[1];code,corpus=js('/api/evaluation/corpus');assert code==200 and len(corpus['corpus'])==48 and len(corpus['queries'])==27;assert get('/api/status',headers={'Sec-Fetch-Site':'cross-site'})[0]==403
        print('PASS: local HTTP server startup, HTML/CSP, blocked invalid Host, no secret serving, isolated datasets, dashboard, assignment persistence, search, model fail-closed, validation, multilingual intake, deduplication, CSV import and export, evaluation endpoint.')
    finally:p.terminate();p.wait(timeout=10)
