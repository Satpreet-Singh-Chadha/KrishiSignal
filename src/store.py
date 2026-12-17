import csv,datetime as dt,hashlib,json,re,sqlite3,unicodedata
from pathlib import Path
import config as c
SCHEMA='''CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, dataset TEXT NOT NULL, date TEXT NOT NULL,state TEXT NOT NULL,district TEXT NOT NULL,crop TEXT NOT NULL,language TEXT NOT NULL,text TEXT NOT NULL,source TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS by_scope ON reports(dataset,state,crop,date);
CREATE TABLE IF NOT EXISTS actions (id TEXT PRIMARY KEY, status TEXT NOT NULL, owner TEXT NOT NULL, note TEXT NOT NULL, updated TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY,value TEXT NOT NULL);'''
def connect(path=None):
    path=Path(path or c.DB); path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path,timeout=20); db.row_factory=sqlite3.Row; db.execute('PRAGMA journal_mode=WAL'); db.executescript(SCHEMA); return db

def clean(value,maxlen):
    x=unicodedata.normalize('NFC',str(value or '')).strip()
    x=re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]','',x)
    return ' '.join(x.split())[:maxlen]
def redact(x):
    x=re.sub(r'(?<!\d)(?:\+?91[ -]?)?[6-9]\d{9}(?!\d)','[PHONE REDACTED]',x)
    x=re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}','[EMAIL REDACTED]',x)
    x=re.sub(r'(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)','[ID REDACTED]',x)
    return x

def normalize(row,dataset,source):
    m={str(k).lower().replace('_',''):v for k,v in row.items()}
    def get(*ks): return next((m[k] for k in ks if k in m and m[k] not in (None,'')),'')
    date=clean(get('date','createdon'),40)[:10]
    try: dt.date.fromisoformat(date)
    except ValueError: raise ValueError('Valid ISO date required.')
    text=redact(clean(get('text','querytext'),1500))
    state=clean(get('state','statename'),70).title(); district=clean(get('district','districtname'),70).title(); crop=clean(get('crop'),100).title()
    if len(text)<4 or not state or not district or not crop: raise ValueError('Report requires text, state, district, crop and date.')
    language=clean(get('language'),20).lower() or 'unknown'
    block=clean(get('blockname'),70).title()
    rid=clean(get('id','kcccallid'),100) or hashlib.sha256(json.dumps([date,state,district,block,crop,text],ensure_ascii=False).encode()).hexdigest()[:24]
    return (dataset+':'+rid,dataset,date,state,district,crop,language,text,source)

def insert(db,row,dataset,source):
    data=normalize(row,dataset,source)
    cur=db.execute('INSERT OR IGNORE INTO reports VALUES (?,?,?,?,?,?,?,?,?)',data)
    return data[0],bool(cur.rowcount)

def import_file(db,path,dataset,source,limit=None):
    count=skipped=duplicate=0
    with open(path,encoding='utf-8-sig',newline='') as f:
        rows=(json.loads(l) for l in f if l.strip()) if str(path).endswith('.jsonl') else csv.DictReader(f)
        for i,row in enumerate(rows):
            if limit is not None and i>=limit: break
            try:
                _,added=insert(db,row,dataset,source); count+=int(added); duplicate+=int(not added)
            except (ValueError,TypeError,AttributeError): skipped+=1
    db.commit(); return {'inserted':count,'duplicates':duplicate,'invalid':skipped}

def seed(db):
    if db.execute("SELECT 1 FROM settings WHERE key='seed_v1'").fetchone():return
    import_file(db,c.ROOT/'data'/'seed_historical.csv','historical','KCC public mirror excerpt (2016; skylord/KCC-Sample-Dataset-100k)')
    import_file(db,c.ROOT/'data'/'demo.csv','scenario','Authored synthetic scenario — NOT real calls')
    db.execute("INSERT OR IGNORE INTO settings VALUES ('seed_v1','yes')");db.commit()

def reports(db,dataset,state='',crop='',limit=5000):
    sql='SELECT * FROM reports WHERE dataset=?'; p=[dataset]
    for k,v in [('state',state),('crop',crop)]:
        if v: sql+=f' AND {k}=?';p.append(v)
    sql+=' ORDER BY date,id LIMIT ?'; p.append(limit)
    return [dict(r) for r in db.execute(sql,p)]
