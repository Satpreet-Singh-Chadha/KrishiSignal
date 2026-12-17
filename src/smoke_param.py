import tempfile,sys
from pathlib import Path
import config as c,store
from embeddings import Param,ModelError
with tempfile.TemporaryDirectory() as tmp:
    db=store.connect(Path(tmp)/'smoke.sqlite')
    try:
        v=Param(db).encode(['कपास की फसल में कीट','Pest affecting the cotton crop'])
        print('Actual response shape:',v.shape,'; example cosine:',float(v[0]@v[1]))
    except ModelError as e:print('Param smoke test failed:',e);sys.exit(1)
    finally:db.close()
