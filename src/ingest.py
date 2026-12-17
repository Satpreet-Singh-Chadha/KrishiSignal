"""Import an authorized KCC CSV/JSONL or fetch official OGD API records."""
import argparse,json,os,urllib.parse,urllib.request,re,tempfile
import store
p=argparse.ArgumentParser();sub=p.add_subparsers(dest='command',required=True)
f=sub.add_parser('file');f.add_argument('path');f.add_argument('--source',required=True);f.add_argument('--limit',type=int)
a=sub.add_parser('ogd');a.add_argument('--resource',required=True);a.add_argument('--limit',type=int,default=500);a.add_argument('--state');a.add_argument('--district')
args=p.parse_args();db=store.connect();store.seed(db)
if args.command=='file':print(store.import_file(db,args.path,'imported',args.source,args.limit))
else:
    key=os.getenv('OGD_API_KEY');assert key,'Set OGD_API_KEY separately; never use the Param key.'
    if not re.fullmatch(r'[a-zA-Z0-9-]{10,80}',args.resource):raise SystemExit('Invalid resource ID')
    totals={'inserted':0,'duplicates':0,'invalid':0}
    for offset in range(0,args.limit,100):
        params={'api-key':key,'format':'json','limit':min(100,args.limit-offset),'offset':offset}
        if args.state:params['filters[StateName]']=args.state
        if args.district:params['filters[DistrictName]']=args.district
        try:
            with urllib.request.urlopen('https://api.data.gov.in/resource/'+args.resource+'?'+urllib.parse.urlencode(params),timeout=30) as r: records=json.load(r)['records']
        except Exception:raise SystemExit('OGD request failed; check network, resource, field names and data key.') from None
        if not records:break
        for row in records:
            try:_,ok=store.insert(db,row,'imported','data.gov.in / '+args.resource);totals['inserted']+=int(ok);totals['duplicates']+=int(not ok)
            except (ValueError,TypeError,AttributeError):totals['invalid']+=1
        db.commit()
    print(totals)
db.close()
