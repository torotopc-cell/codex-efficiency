import copy
import csv
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'skills' / 'codex-efficiency' / 'scripts'

def module(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / (name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

q = module('quota_eval'); s = module('session_usage'); legacy = module('compare_runs')

class QuotaTest(unittest.TestCase):
    def setUp(self):
        self.path = ROOT / 'examples' / 'quota-runs.csv'
        self.groups = q.load(self.path)
        self.pair = next(iter(self.groups.values()))
    def evaluate(self): return q.evaluate(self.groups, 1)
    def mutate_csv(self, **kw):
        with self.path.open(newline='') as f:
            reader = csv.DictReader(f); rows = list(reader); names = reader.fieldnames
        rows[1].update(kw)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'data.csv'
            with p.open('w', newline='') as f:
                writer=csv.DictWriter(f, fieldnames=names); writer.writeheader(); writer.writerows(rows)
            return q.evaluate(q.load(p),1)
    def test_example(self):
        r=self.evaluate(); self.assertTrue(r['strict_observed_screen_passed']); self.assertEqual(r['primary_five_hour']['observed_work_multiplier'],2)
        self.assertAlmostEqual(r['primary_five_hour']['conservative_work_multiplier'],29/16)
        self.assertAlmostEqual(r['secondary_weekly']['observed_work_multiplier'],2.5)
    def test_resolution_blocks_weak_result(self):
        self.pair['candidate']['five']=29; self.assertFalse(self.evaluate()['strict_observed_screen_passed'])
    def test_zero_candidate_not_infinite_claim(self):
        self.pair['candidate']['five']=0; r=self.evaluate()['primary_five_hour']; self.assertIsNone(r['observed_work_multiplier']); self.assertEqual(r['conservative_work_multiplier'],29)
    def test_quality_speed_failure(self):
        self.pair['candidate'].update(quality=99.99,seconds=60.01,passed=False)
        r=self.evaluate(); self.assertFalse(r['strict_observed_screen_passed']); self.assertEqual(len(r['quality_speed_regressions'][0]['reasons']),3)
    def test_weekly_regression(self):
        self.pair['candidate']['week']=11; self.assertFalse(self.evaluate()['strict_observed_screen_passed'])
    def test_reset(self):
        r=self.mutate_csv(five_reset_after='2026-12-16T20:00:00+01:00'); self.assertEqual(r['eligible_pairs'],0)
    def test_equivalent_timezone(self):
        r=self.mutate_csv(five_reset_after='2026-12-15T19:00:00Z'); self.assertEqual(r['eligible_pairs'],1)
    def test_saturated(self): self.assertEqual(self.mutate_csv(five_after='100')['eligible_pairs'],0)
    def test_decrease(self): self.assertEqual(self.mutate_csv(five_after='20')['eligible_pairs'],0)
    def test_other_activity(self): self.assertEqual(self.mutate_csv(isolated='false')['eligible_pairs'],0)
    def test_incomplete(self): self.assertEqual(self.mutate_csv(meter_complete='false')['eligible_pairs'],0)
    def test_settings(self): self.assertEqual(self.mutate_csv(settings_id='other')['eligible_pairs'],0)
    def test_invalid_quota_and_quality(self):
        r=self.mutate_csv(five_after='nan', passed='false'); self.assertEqual(r['eligible_pairs'],0); self.assertEqual(len(r['quality_speed_regressions']),1)
    def test_bad_resolution(self):
        for value in (0,-1,float('nan')):
            with self.assertRaises(ValueError): q.evaluate(self.groups,value)
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.csv'; data=self.path.read_text(); p.write_text(data+data.splitlines()[1]+'\n')
            with self.assertRaises(ValueError): q.load(p)

class SessionTest(unittest.TestCase):
    def test_counters_and_privacy(self):
        def event(used, limit='codex'):
            return {'type':'event_msg','payload':{'type':'token_count','info':{'total_token_usage':{'input_tokens':100,'cached_input_tokens':80,'output_tokens':20,'reasoning_output_tokens':5,'secret':'do not print'}},'rate_limits':{'limit_id':limit,'primary':{'window_minutes':300,'used_percent':used,'resets_at':1234},'secondary':{'window_minutes':10080,'used_percent':2,'resets_at':5678}}}}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.jsonl'; p.write_text('\n'.join([json.dumps({'type':'message','payload':'secret message'}),json.dumps(event(10)),json.dumps(event(20)),json.dumps(event(99,'other')), '{bad']))
            r=s.read(p); self.assertEqual(r['first_observed_windows']['300']['used_percent'],10); self.assertEqual(r['last_observed_windows']['300']['used_percent'],20); self.assertEqual(r['malformed_lines'],1); self.assertNotIn('secret',json.dumps(r)); self.assertEqual(r['last_cumulative_token_counters']['reasoning_output_tokens'],5)
    def test_missing_fields(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.jsonl'; p.write_text('{"type":"event_msg","payload":{"type":"token_count"}}\n'); r=s.read(p); self.assertIsNone(r['last_cumulative_token_counters']); self.assertEqual(r['first_observed_windows'],{})

class LegacyTest(unittest.TestCase):
    def test_basic(self):
        g={('a','1'):{'baseline':dict(usage=100,seconds=10,passed=True,quality=100),'candidate':dict(usage=50,seconds=9,passed=True,quality=100)}}
        self.assertTrue(legacy.compare(g,'tokens')['strict_screen_passed']); self.assertEqual(legacy.compare(g,'tokens')['usage_savings_pct'],50)

if __name__ == '__main__': unittest.main()
