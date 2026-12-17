"""Local configuration. Secrets never appear in API responses or source files."""
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent
EVAL_DIR=REPO/"evaluation"
EXTRA_DIR=REPO/"extra"
# Tiny .env reader; no interpolation/execution. Existing environment wins.
for line in (REPO/'.env').read_text(encoding='utf-8').splitlines() if (REPO/'.env').exists() else []:
    if line.strip() and not line.lstrip().startswith('#') and '=' in line:
        key,val=line.split('=',1)
        if val.strip(): os.environ.setdefault(key.strip(),val.strip().strip('"\''))
DB=Path(os.getenv('KRISHI_DB',str(REPO/'runtime'/'krishi.sqlite3')))
ENDPOINT=os.getenv('PARAM_EMBEDDINGS_URL','').strip()
KEY=os.getenv('PARAM_API_KEY','').strip()
EVENT_URL='https://api-3cf4b59f.bharatgen.com/v1/embeddings'
PROFILE=os.getenv('PARAM_PROFILE','event' if ENDPOINT==EVENT_URL else 'selfhost').strip()
MODEL=os.getenv('PARAM_MODEL','param2-embedding' if PROFILE=='event' else '').strip()
DIM=int(os.getenv('PARAM_DIMENSIONS','2048' if PROFILE=='event' else '512'))
BATCH=int(os.getenv('PARAM_BATCH_SIZE','1' if PROFILE=='event' else '16'))
THRESHOLD=float(os.getenv('PARAM_CLUSTER_THRESHOLD','0.78'))
QUERY_INSTRUCTION='Retrieve text based on user query.'

MIN_SCORE=float(os.getenv("PARAM_MIN_SCORE","0.55"))
