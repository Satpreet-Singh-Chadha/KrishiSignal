import unittest,sys,json,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'upgrade'))
import real_benchmark as rb,build_demo,calibrate
import finalize_submission as final
class Upgrade(unittest.TestCase):
    def rows(self):
        words='alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau upsilon'.split()
        return [dict(KCCCallID=i+1,CreatedOn='2020-01-01',StateName='Maharashtra',DistrictName='Pune',Crop='Cotton',QueryType='Plant Protection' if i<10 else 'Water Management',QueryText='cotton leaf concern '+w) for i,w in enumerate(words)]
    def test_split_deterministic_disjoint(self):
        rows=self.rows();a,b,c=rb.make_split(rows,20,8);a2,b2,c2=rb.make_split(rows[::-1],20,8);self.assertEqual([r['id'] for r in a],[r['id'] for r in a2]);self.assertEqual([r['id'] for r in b],[r['id'] for r in b2]);self.assertFalse({r['text_key'] for r in a}&{r['text_key'] for r in b});self.assertTrue(b)
    def test_privacy_filter(self):
        r=self.rows()[0];r['QueryText']='Call my phone number 9876543210 for details';self.assertIsNone(rb.eligible(r))
    def test_answers_ignored(self):
        r=self.rows()[0];r['KccAns']='PRIVATE ANSWER';self.assertNotIn('PRIVATE ANSWER',str(rb.eligible(r)))
    def test_rank_metrics(self):
        d=[{'id':str(i),'label':str(i%2)} for i in range(6)];x=rb.ranks_metrics([6,5,4,3,2,1],d,{'id':'test','label':'0'});self.assertEqual(x['top1'],1);self.assertEqual(x['recall_at_5'],1);self.assertAlmostEqual(x['precision_at_5'],.6)
    def test_replay_refuses_baseline_as_live(self):
        raw=json.loads((final.E/'baseline_build.json').read_text(encoding='utf-8'))
        with self.assertRaises(ValueError):build_demo.build(raw)
        page=build_demo.build(raw,True);self.assertIn('Baseline-only development preview',page);self.assertNotIn('/*PAYLOAD*/',page)
    def test_calibration_uses_development_only(self):
        rows=[dict(score=.9,positive=True,correct=True),dict(score=.6,positive=False,correct=False)]
        t=calibrate.choose(rows)["threshold"];self.assertGreaterEqual(t,.6);self.assertLess(t,.9)
        self.assertEqual(calibrate.assess(rows,t)["false_accept_rate"],0)
        self.assertEqual(calibrate.assess(rows,t)["positive_success"],1)
    def test_escape(self):
        # Real evaluator validates CSV and rankings; preview includes DOM textContent, not HTML insertion.
        raw=json.loads((final.E/'baseline_build.json').read_text(encoding='utf-8'));page=build_demo.build(raw,True);self.assertNotIn('.innerHTML',page);self.assertIn('textContent',page)
if __name__=='__main__':unittest.main()
