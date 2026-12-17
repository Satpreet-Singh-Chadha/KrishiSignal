import copy,json,unittest
import finalize_submission as final
class Evidence(unittest.TestCase):
    def setUp(self):self.raw=json.loads((final.E/'baseline_build.json').read_text(encoding='utf-8'))
    def test_real_baseline_rank_recomputation(self):
        docs,queries=final.verify(self.raw,require_live=False)
        self.assertEqual((len(docs),len(queries)),(48,27))
    def test_refuse_aggregate_only(self):
        with self.assertRaises((KeyError,ValueError)):final.verify(json.loads((final.E/'reported_live_summary.json').read_text(encoding='utf-8')))
    def test_refuse_baseline_as_live(self):
        with self.assertRaises(ValueError):final.verify(self.raw)
    def test_detect_modified_rank(self):
        self.raw['lexical']['per_query'][0]['ranked']=['fake-id']
        with self.assertRaises(ValueError):final.verify(self.raw,require_live=False)
    def test_detect_modified_metric(self):
        self.raw['lexical']['cross_recall_at_5']=1
        with self.assertRaises(ValueError):final.verify(self.raw,require_live=False)
    def test_detect_wrong_pair_count(self):
        self.raw['lexical']['pair_counts']['fn']=1
        with self.assertRaises(ValueError):final.verify(self.raw,require_live=False)
