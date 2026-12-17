"""Local mechanical throughput benchmark; no model inference or quality claims."""
import tempfile,time,json,datetime,statistics,sys
from pathlib import Path
import config as c,store,engine
import numpy as np
out={'note':'Synthetic stress workload; repeated texts with distinct IDs and dates. No semantic model inference. Single local process; not production capacity. Latency is median of 3 local lexical searches and one cluster build.' ,'runs':[]}
for n in [1000,5000]:
    with tempfile.TemporaryDirectory() as d:
        db=store.connect(Path(d)/'bench.sqlite');start=time.perf_counter()
        for i in range(n):
            r={'id':str(i),'date':(datetime.date(2026,11,1)+datetime.timedelta(days=i%40)).isoformat(),'state':f'State {i%10}','district':f'District {i%40}','crop':f'Crop {i%15}','text':f'Field issue {i%60} crop concern reported in region {i%12}'};store.insert(db,r,'imported','synthetic stress only')
        db.commit();ingest=time.perf_counter()-start;rows=store.reports(db,'imported');start=time.perf_counter();gs=engine.clusters(db,rows);group=time.perf_counter()-start;tim=[]
        for _ in range(3):start=time.perf_counter();engine.search(db,rows,'field issue crop concern','lexical',10);tim.append((time.perf_counter()-start)*1000)
        out['runs'].append({'records':n,'ingest_seconds':round(ingest,4),'lexical_cluster_seconds':round(group,4),'groups':len(gs),'lexical_search_median_ms':round(statistics.median(tim),3)})
        db.close()
(c.EVAL_DIR/'benchmark.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
