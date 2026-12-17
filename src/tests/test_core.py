import csv,json,sqlite3,tempfile,unittest,threading
from pathlib import Path
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import numpy as np
import config as c,store,engine
from embeddings import Param,ModelError

class Core(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.db=store.connect(Path(self.tmp.name)/'test.sqlite');store.seed(self.db)
    def tearDown(self):self.db.close();self.tmp.cleanup()
    def test_seed_idempotent_and_separate(self):
        store.seed(self.db);self.assertEqual(len(store.reports(self.db,'historical')),20);self.assertEqual(len(store.reports(self.db,'scenario')),48)
    def test_duplicate_redaction(self):
        row={'date':'2026-12-16','state':'Maharashtra','district':'Jalna','crop':'Cotton','text':'Need help, phone 9876543210 and test@example.com'}
        rid,ok=store.insert(self.db,row,'imported','test');self.assertTrue(ok);self.assertFalse(store.insert(self.db,row,'imported','test')[1]);r=store.reports(self.db,'imported')[0];self.assertNotIn('9876543210',r['text']);self.assertNotIn('test@example.com',r['text'])
    def test_invalid(self):
        with self.assertRaises(ValueError):store.insert(self.db,{'date':'bad'},'imported','test')
    def test_multilingual_tokenization(self):self.assertEqual(engine.tokens('कपास में'),['कपास','में']);self.assertTrue(engine.tokens('ଧାନ'));self.assertTrue(engine.tokens('ಮೆಕ್ಕೆಜೋಳ'))
    def test_bm25_and_empty(self):
        docs=store.reports(self.db,'scenario');hits=engine.search(self.db,docs,'Pink bollworm cotton','lexical',3);self.assertIn('pink bollworm',hits[0]['text'].lower());self.assertEqual(engine.search(self.db,docs,'zzzzxxyy','lexical'),[])
    def test_clusters_partition_and_scope(self):
        rows=store.reports(self.db,'scenario');groups=engine.clusters(self.db,rows,'lexical');self.assertEqual(sum(g['count'] for g in groups),len(rows));self.assertEqual(len({m['id'] for g in groups for m in g['members']}),len(rows));self.assertTrue(all(len({(m['state'],m['crop']) for m in g['members']})==1 for g in groups))
    def test_action_persistence(self):
        rows=store.reports(self.db,'historical');g=engine.clusters(self.db,rows)[0];self.db.execute('INSERT INTO actions VALUES (?,?,?,?,?)',(g['id'],'Assigned','Field team','Review','2026-12-16'));self.db.commit();self.assertEqual(engine.clusters(self.db,rows)[0]['action']['status'],'Assigned')
    def test_model_fail_closed(self):
        with patch.object(c,'ENDPOINT',''):
            with self.assertRaises(ModelError):engine.search(self.db,store.reports(self.db,'scenario'),'cotton','param')
    def test_invalid_model_url(self):
        with patch.object(c,'ENDPOINT','http://example.com/v1/embeddings'):
            with self.assertRaises(ModelError):Param(self.db).encode(['test'])
    def test_contract_and_cache_mock_only(self):
        # Transport fixture only: fixed artificial vectors verify HTTP/schema/cache; NOT model evaluation.
        calls=[]
        class Fixture(BaseHTTPRequestHandler):
            def do_POST(self):
                data=json.loads(self.rfile.read(int(self.headers['Content-Length'])));calls.append(data);dim=data['dimensions'];res={'data':[{'index':i,'embedding':[1.0]+[0.0]*(dim-1)} for i in range(len(data['input']))]};body=json.dumps(res).encode();self.send_response(200);self.end_headers();self.wfile.write(body)
            def log_message(self,*args):pass
        http=ThreadingHTTPServer(('127.0.0.1',0),Fixture);threading.Thread(target=http.serve_forever,daemon=True).start()
        try:
            with patch.object(c,'ENDPOINT',f'http://127.0.0.1:{http.server_port}/v1/embeddings'),patch.object(c,'DIM',256),patch.object(c,'KEY',''):
                p=Param(self.db);a=p.encode(['one','two']);b=p.encode(['one','two']);self.assertEqual(a.shape,(2,256));np.testing.assert_allclose(a,b);self.assertEqual(len(calls),1);p.encode(['one'],c.QUERY_INSTRUCTION,cache=False);self.assertEqual(calls[-1]['instruction'],c.QUERY_INSTRUCTION)
        finally:http.shutdown();http.server_close()
    def test_event_exact_scalar_contract(self):
        # Fake local transport only; no live model or actual key.
        calls=[]
        class Fixture(BaseHTTPRequestHandler):
            def do_POST(self):
                data=json.loads(self.rfile.read(int(self.headers['Content-Length'])));calls.append((data,self.headers.get('Authorization')))
                body=json.dumps({'data':[{'index':0,'embedding':[1.0]+[0.0]*255}]}).encode();self.send_response(200);self.end_headers();self.wfile.write(body)
            def log_message(self,*args):pass
        http=ThreadingHTTPServer(('127.0.0.1',0),Fixture);threading.Thread(target=http.serve_forever,daemon=True).start()
        try:
            with patch.object(c,'ENDPOINT',f'http://127.0.0.1:{http.server_port}/v1/embeddings'),patch.object(c,'PROFILE','event'),patch.object(c,'MODEL','param2-embedding'),patch.object(c,'DIM',256),patch.object(c,'KEY','fixture-token'):
                p=Param(self.db);v=p.encode(['first','second']);self.assertEqual(v.shape,(2,256));self.assertEqual(calls,[({'model':'param2-embedding','input':'first'},'Bearer fixture-token'),({'model':'param2-embedding','input':'second'},'Bearer fixture-token')]);p.encode(['first'],c.QUERY_INSTRUCTION);self.assertEqual(len(calls),2)
                with patch.object(c,'DIM',2048):self.assertEqual(p._call(['probe'],'',probe=True).shape,(1,256))
        finally:http.shutdown();http.server_close()
if __name__=='__main__':unittest.main()
