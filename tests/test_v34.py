import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from test_measurement import ROOT

SCRIPTS = ROOT / 'skills' / 'codex-efficiency-plus' / 'scripts'
sys.path.insert(0, str(SCRIPTS))
from read_ranges import read_ranges
from usage_profile import weighted_mix, profile

class V34(unittest.TestCase):
    def test_exact_overlap_and_crlf(self):
        with tempfile.TemporaryDirectory() as d:
            a = Path(d)/'a.txt'; b = Path(d)/'b.txt'
            a.write_bytes('a\r\nbé\r\nc\nd'.encode()); b.write_bytes(b'1\n2\n')
            r=read_ranges([(a,2,3),(a,1,2),(b,2,2),(a,4,4)])
            self.assertEqual(len(r['blocks']),2)
            self.assertEqual(r['blocks'][0]['text'],'a\r\nbé\r\nc\nd')
            self.assertEqual(r['blocks'][1]['text'],'2\n')
            self.assertEqual(r['selected_bytes'],len(a.read_bytes())+2)
    def test_disjoint_and_no_extra_lines(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x';p.write_bytes(b'a\nsecret\nc\n')
            r=read_ranges([(p,1,1),(p,3,3)])
            self.assertEqual([x['text'] for x in r['blocks']],['a\n','c\n'])
    def test_reject_invalid_bounds_budget_and_binary(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x';p.write_bytes(b'a\n\xff')
            for args in ([(p,0,1)],[(p,2,1)],[(p,3,3)],[(p,2,2)]):
                with self.assertRaises((ValueError,UnicodeError)):read_ranges(args)
            with self.assertRaises(ValueError):read_ranges([(p,1,1)],1)
    def test_no_partial_output(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x';p.write_bytes(b'valid\n')
            r=subprocess.run([sys.executable,str(SCRIPTS/'read_ranges.py'),'--range',str(p),'1','1','--range',str(p),'3','3'],capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
    def test_weighted_mix_no_double_count(self):
        r=weighted_mix(dict(input_tokens=100,cached_input_tokens=80,output_tokens=20,reasoning_output_tokens=15),['1','.1','5'])
        self.assertAlmostEqual(r['share_percent']['reasoning_output'],58.59)
        self.assertAlmostEqual(sum(r['share_percent'].values()),100,places=1)
    def test_missing_and_invalid_weights(self):
        self.assertIsNone(weighted_mix({},[1,1,1]))
        c=dict(input_tokens=1,cached_input_tokens=0,output_tokens=1)
        self.assertEqual(weighted_mix(c,[1,1,1])['share_percent']['all_output'],50)
        for weights in ([0,0,0],['NaN',1,1],[-1,1,1]):
            with self.assertRaises(ValueError):weighted_mix(c,weights)
    def test_profile_privacy(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'secret.jsonl'
            p.write_text(json.dumps({'type':'event_msg','payload':{'type':'token_count','info':{'total_token_usage':dict(input_tokens=100,cached_input_tokens=80,output_tokens=20,reasoning_output_tokens=10,secret='PRIVATE')}}})+'\n')
            r=profile(p,['1','.1','5']);self.assertNotIn('PRIVATE',json.dumps(r));self.assertNotIn(str(p),json.dumps(r))
    def test_policy_still_default(self):
        self.assertIn('For every task, load and apply', (ROOT/'AGENTS.md').read_text())
        self.assertIn('allow_implicit_invocation: true',(ROOT/'skills/codex-efficiency-plus/agents/openai.yaml').read_text())
