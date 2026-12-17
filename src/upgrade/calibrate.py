"""Threshold calibration on authored positive topics and new authored negatives.
Separate development/test topics; no changes to production defaults automatically.
"""
import argparse,csv,datetime as dt,getpass,json,os,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import config as c,store
from embeddings import Param,ModelError
DEV_TOPICS={'cotton_pink','paddy_flood','onion_price','maize_seed'}
NEG_DEV=['Can I renew my passport online?','कृपया मेरा मोबाइल रिचार्ज करें','How do I replace my debit card?','मुंबई में आज कौन सी फिल्म लगी है?','कपड़ों पर लगे दाग कैसे निकालें?','Find an onion recipe for dinner','How to repair my kitchen water tap?','Where do I buy cotton shirts?','रेलवे स्टेशन तक जाने का रास्ता','What is the school examination schedule?','Which television should I buy?','My laptop keyboard stopped working']
NEG_TEST=['How do I cancel an airline ticket?','मेरे फोन की स्क्रीन टूट गई है','How can I apply for a driving licence?','कापसाचा शर्ट धुण्याची पद्धत सांगा','How to make rice pudding at home?','मेरे घर की पानी की टंकी लीक हो रही है','Price of a bag of popcorn at the cinema','What causes yellow stains on a cotton shirt?','ಹೊಸ ಬ್ಯಾಂಕ್ ಖಾತೆ ತೆರೆಯುವುದು ಹೇಗೆ?','What is the football match result?','प्याज काटते समय आँखों में जलन क्यों होती है?','Find a waterproof phone case for the rainy season']

def assess(items,t):
    # Correct acceptance requires relevant top-1 AND sufficient score. Wrong matches not credited.
    accepted=[r for r in items if r['score']>t];pos=[r for r in items if r['positive']];neg=[r for r in items if not r['positive']]
    good=sum(r['positive'] and r['correct'] for r in accepted);bad=len(accepted)-good
    return {'threshold':float(t),'positive_queries':len(pos),'negative_queries':len(neg),'accepted_correct':good,'accepted_wrong':bad,'precision':good/max(1,len(accepted)),'positive_success':good/max(1,len(pos)),'false_accept_rate':sum(not r['positive'] for r in accepted)/max(1,len(neg))}
def choose(dev):
    choices=[assess(dev,t) for t in np.arange(.40,.951,.025)];return max(choices,key=lambda x:(2*x['positive_success']-3*x['false_accept_rate']-x['accepted_wrong']/max(1,len(dev)),x['precision'],x['threshold']))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.parse_args()
    c.ENDPOINT=c.EVENT_URL;c.PROFILE='event';c.MODEL='param2-embedding';c.DIM=2048;c.BATCH=1;c.KEY=(os.environ.get('PARAM_API_KEY') or getpass.getpass('BharatGen key (hidden): ')).strip()
    if not c.KEY:raise SystemExit('API key required')
    docs=list(csv.DictReader((c.EVAL_DIR/'corpus.csv').open(encoding='utf-8-sig')));queries=list(csv.DictReader((c.EVAL_DIR/'queries.csv').open(encoding='utf-8-sig')))
    # Only the 24 positive original queries + newly authored negatives. No tuning on original published aggregate.
    db=store.connect();model=Param(db)
    try:
        c.DIM=model._call(['Namaste from Param Embedding'],'',probe=True).shape[1]
        a=model.encode([d['text'] for d in docs]);all_results={};t0=time.perf_counter()
        for stage,neg in [('development',NEG_DEV),('heldout',NEG_TEST)]:
            rows=[q for q in queries if q['label']!='NONE' and (q['label'] in DEV_TOPICS)==(stage=='development')]+[{'id':stage+'-negative-'+str(i),'text':text,'label':'NONE','language':'authored'} for i,text in enumerate(neg)]
            v=model.encode([q['text'] for q in rows]);out=[]
            for q,scores in zip(rows,v@a.T):
                i=int(np.argmax(scores));out.append({'id':q['id'],'query':q['text'],'label':q['label'],'positive':q['label']!='NONE','correct':q['label']==docs[i]['label'],'score':float(scores[i]),'top_report_id':docs[i]['id'],'top_report_text':docs[i]['text'],'top_label':docs[i]['label']})
            all_results[stage]=out
        best=choose(all_results['development']);result={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'note':'Authored threshold stress test, not independent real-world validation. Development and test positive topics disjoint, negatives separately authored. The entire original corpus is searched for all queries; no production threshold changed. Score is cosine similarity, not probability. Candidate threshold selected only on development examples. Default comparison 0.55.','development_topics':sorted(DEV_TOPICS),'chosen_threshold':best['threshold'],'development_chosen':best,'heldout_default':assess(all_results['heldout'],.55),'heldout_chosen':assess(all_results['heldout'],best['threshold']),'per_query':all_results,'wall_seconds':round(time.perf_counter()-t0,2)}
        path=c.EVAL_DIR/'threshold_calibration.json';path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='per_query'},ensure_ascii=False,indent=2))
    except ModelError as e:raise SystemExit('Calibration incomplete: '+str(e)) from None
    finally:db.close()
if __name__=='__main__':main()
