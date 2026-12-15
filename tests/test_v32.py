import unittest
from test_measurement import s, ROOT

class V32(unittest.TestCase):
    def test_composition(self):
        r = s.breakdown(dict(input_tokens=100, cached_input_tokens=80, output_tokens=20, reasoning_output_tokens=15))
        self.assertEqual(r['uncached_input_tokens'], 20)
        self.assertEqual(r['non_reasoning_output_tokens'], 5)
        self.assertEqual(r['reasoning_output_tokens_share_percent'], 75)
    def test_missing_and_invalid(self):
        self.assertIsNone(s.breakdown(None))
        self.assertIsNone(s.breakdown(dict(input_tokens=100,cached_input_tokens=101,output_tokens=20,reasoning_output_tokens=-1)))
        self.assertIsNone(s.breakdown(dict(input_tokens=100)))
    def test_zero(self):
        self.assertIsNone(s.breakdown(dict(output_tokens=0,reasoning_output_tokens=0))['reasoning_output_tokens_share_percent'])
    def test_large(self):
        self.assertEqual(s.breakdown(dict(input_tokens=10**400,cached_input_tokens=10**400))['cached_input_tokens_share_percent'],100)
    def test_global_policy(self):
        p = ROOT / 'AGENTS.md'
        self.assertEqual(p.read_bytes(), (ROOT / 'examples/AGENTS.md').read_bytes())
        self.assertIn('For every task, load and apply', p.read_text())
