"""Start real Param inference; optionally rerun the evaluation, without writing a key."""
import argparse, os, sys, sqlite3, subprocess
from getpass import getpass
from pathlib import Path
import config as c
from embeddings import Param, ModelError

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evaluate',action='store_true',help='Run a fresh paired evaluation (uses event API quota).')
    parser.add_argument('--port',type=int,default=8765)
    args=parser.parse_args()
    key=(os.environ.get('PARAM_API_KEY') or getpass('BharatGen API key (hidden): ')).strip()
    if not key or any(x in key for x in '\r\n'): raise SystemExit('A valid key is required.')
    c.ENDPOINT=c.EVENT_URL;c.KEY=key;c.MODEL='param2-embedding';c.PROFILE='event';c.DIM=2048;c.BATCH=1
    print('Probing official event endpoint via '+('Windows PowerShell' if os.name=='nt' else 'Python HTTP')+'...',flush=True)
    try:
        with sqlite3.connect(':memory:') as db:
            dimensions=Param(db)._call(['Namaste from Param Embedding'],'',probe=True).shape[1]
    except ModelError as e: raise SystemExit('Live model unavailable: '+str(e)+'\nUse python src/app.py to inspect recorded evaluation and baseline.')
    print('Genuine response received; dimensions:',dimensions,flush=True)
    env=dict(os.environ,PARAM_EMBEDDINGS_URL=c.EVENT_URL,PARAM_API_KEY=key,PARAM_MODEL=c.MODEL,PARAM_PROFILE='event',PARAM_DIMENSIONS=str(dimensions),PARAM_BATCH_SIZE='1',PARAM_CLUSTER_THRESHOLD='0.78',PARAM_MIN_SCORE='0.55')
    if args.evaluate:
        subprocess.run([sys.executable,str(c.ROOT/'smoke_param.py')],cwd=c.ROOT,env=env,check=True)
        subprocess.run([sys.executable,str(c.ROOT/'evaluate.py'),'--live'],cwd=c.ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(c.ROOT/'app.py'),'--port',str(args.port)],cwd=c.ROOT,env=env,check=True)
