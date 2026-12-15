import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from test_measurement import ROOT, SCRIPTS

PLUS = ROOT / 'skills' / 'codex-efficiency-plus' / 'scripts'


class V33(unittest.TestCase):
    def command(self, d, *args, code):
        result = subprocess.run([sys.executable, str(PLUS / 'focus.py'), '--directory', d,
                                 *args, '--', sys.executable, '-c', code], capture_output=True, text=True)
        return result, json.loads(result.stdout)

    def test_exact_capture_and_failure(self):
        with tempfile.TemporaryDirectory() as d:
            result, report = self.command(d, '--match', 'ERR', '--tail', '1',
                code='import os; import sys; exec("import msvcrt; msvcrt.setmode(1, os.O_BINARY); msvcrt.setmode(2, os.O_BINARY)" if sys.platform == "win32" else ""); os.write(1,b"start\\nERR\\x00\\xff\\n"); os.write(2,b"end\\n"); raise SystemExit(7)')
            self.assertEqual(result.returncode, 7)
            self.assertEqual(report['returncode'], 7)
            self.assertEqual(Path(report['log']).read_bytes(), b'start\nERR\x00\xff\nend\n')
            self.assertEqual([x['line'] for x in report['excerpts']], [2,3])
            self.assertEqual(report['lines_not_shown'], 1)

    def test_bounded_and_dedup(self):
        with tempfile.TemporaryDirectory() as d:
            result, report = self.command(d, '--match', 'line', '--limit', '2', '--tail', '2', '--width', '4',
                code='for i in range(4): print("line",i)')
            self.assertEqual(result.returncode, 0)
            self.assertEqual(report['matching_lines'], 4)
            self.assertEqual(report['matches_omitted_from_match_selection'], 2)
            self.assertEqual(report['excerpt_lines'], 4)
            self.assertTrue(all(x['clipped'] for x in report['excerpts']))

    def test_overlap_and_empty(self):
        with tempfile.TemporaryDirectory() as d:
            _, report = self.command(d, '--match', 'x', '--tail', '10', code='print("x")')
            self.assertEqual(report['excerpt_lines'], 1)
            _, report = self.command(d, '--tail', '0', code='pass')
            self.assertEqual(report['lines'], 0)
            self.assertEqual(report['excerpts'], [])

    def test_invalid_regex_does_not_run(self):
        with tempfile.TemporaryDirectory() as d:
            marker = Path(d) / 'marker'
            result = subprocess.run([sys.executable, str(PLUS / 'focus.py'), '--match', '[', '--',
                sys.executable, '-c', f'open({str(marker)!r}, "w").close()'], capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(marker.exists())

    def test_standalone_session_reader(self):
        self.assertEqual((PLUS / 'session_usage.py').read_bytes(), (SCRIPTS / 'session_usage.py').read_bytes())

    def test_activation(self):
        self.assertIn('For every task, load and apply', (ROOT / 'AGENTS.md').read_text())
        self.assertIn('allow_implicit_invocation: true', (ROOT / 'skills/codex-efficiency-plus/agents/openai.yaml').read_text())
