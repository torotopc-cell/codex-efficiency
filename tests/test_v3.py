import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from test_measurement import q, s, SCRIPTS, ROOT


class V3Test(unittest.TestCase):
    def test_baseline_failure_blocks_screen(self):
        groups = q.load(ROOT / 'examples' / 'quota-runs.csv')
        next(iter(groups.values()))['baseline']['passed'] = False
        report = q.evaluate(groups, 1)
        self.assertFalse(report['strict_observed_screen_passed'])
        self.assertFalse(report['primary_observed_screen_passed'])

    def test_weekly_reset_does_not_destroy_five_hour_observation(self):
        groups = q.load(ROOT / 'examples' / 'quota-runs.csv')
        row = next(iter(groups.values()))['candidate']
        row['week'] = None
        row['invalid'].append('week: reset_changed')
        report = q.evaluate(groups, 1)
        self.assertEqual(report['eligible_pairs'], 0)
        self.assertEqual(report['primary_five_hour']['paired_runs'], 1)
        self.assertTrue(report['primary_observed_screen_passed'])
        self.assertFalse(report['strict_observed_screen_passed'])

    def test_exploratory_even_when_strict_passes(self):
        report = q.evaluate(q.load(ROOT / 'examples' / 'quota-runs.csv'), 1)
        self.assertTrue(report['strict_observed_screen_passed'])
        self.assertEqual(report['evidence_status'], 'exploratory_not_a_release_claim')

    def test_huge_integer(self):
        self.assertTrue(s.nonnegative(10**400))
        self.assertFalse(s.nonnegative(True))

    def test_capture_exact_and_exit(self):
        with tempfile.TemporaryDirectory() as d:
            proc = subprocess.run([sys.executable, str(SCRIPTS / 'capture.py'), '--directory', d, '--', sys.executable, '-c', 'import os; os.write(1,b"raw\\x00"); os.write(2,b"err"); raise SystemExit(7)'], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 7)
            report = json.loads(proc.stdout)
            self.assertEqual(report['returncode'], 7)
            self.assertEqual(Path(report['log']).read_bytes(), b'raw\x00err')
            self.assertEqual(report['bytes'], 7)

    def test_capture_launch_error(self):
        with tempfile.TemporaryDirectory() as d:
            proc = subprocess.run([sys.executable, str(SCRIPTS / 'capture.py'), '--directory', d, '--', str(Path(d) / 'not-an-executable')], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 125)
            self.assertTrue(json.loads(proc.stdout)['launch_failed'])

    def test_manifest_and_mode_identity(self):
        manifest = json.loads((ROOT / 'plugin.json').read_text())
        legacy = json.loads((ROOT / '.codex-plugin' / 'plugin.json').read_text())
        self.assertEqual(manifest['version'], legacy['version'])
        for mode in ('codex-efficiency', 'codex-efficiency-plus'):
            self.assertIn('name: ' + mode + '\n', (ROOT / 'skills' / mode / 'SKILL.md').read_text())
        self.assertIn('allow_implicit_invocation: false', (ROOT / 'skills/codex-efficiency-plus/agents/openai.yaml').read_text())
