import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
PLUS = ROOT / 'skills/codex-efficiency-plus'
sys.path.insert(0, str(PLUS / 'scripts'))
from visual_evidence import fingerprint, main, record
from read_ranges import read_ranges


class Captures(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.previous = self.root / 'baseline.json'
        self.report = self.root / 'run.json'
        self.names = ['wide/left.png', 'wide/right.png', 'phone.png']
        (self.root / 'wide').mkdir()
        for name in self.names:
            (self.root / name).write_bytes(b'old')
        record(self.root, self.names, self.previous)

    def test_overwritten_same_size_same_mtime(self):
        path = self.root / self.names[0]
        stamp = path.stat()
        path.write_bytes(b'new')
        os.utime(path, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
        result = record(self.root, self.names[::-1], self.report, self.previous)
        self.assertEqual(result, {'files': 3, 'distinct_byte_contents': 2, 'changed': [self.names[0]],
                                  'added': [], 'omitted': [], 'same_bytes': 2})
        self.assertEqual(path.read_bytes(), b'new')
        self.assertNotIn(str(self.root), self.report.read_text())

    def test_ctime_across_windows_stat_apis(self):
        path = self.root / 'phone.png'
        info = path.stat()
        def handle(delta):
            return SimpleNamespace(st_dev=info.st_dev, st_ino=info.st_ino, st_size=info.st_size,
                                   st_mtime_ns=info.st_mtime_ns, st_ctime_ns=info.st_ctime_ns + delta)
        with patch('visual_evidence.os.fstat', side_effect=[handle(1), handle(1)]):
            self.assertEqual(fingerprint(path)[0], 3)
        with patch('visual_evidence.os.fstat', side_effect=[handle(1), handle(2)]):
            with self.assertRaisesRegex(ValueError, 'changed while being read'):
                fingerprint(path)

    def test_exact_reader_distinguishes_handle_and_path_timestamps(self):
        path = self.root / 'phone.png'
        info = path.stat()
        attrs = {key: getattr(info, key) for key in ('st_dev', 'st_ino', 'st_size', 'st_mtime_ns')}
        opened = SimpleNamespace(**attrs, st_ctime_ns=info.st_ctime_ns + 1)
        changed = SimpleNamespace(**attrs, st_ctime_ns=info.st_ctime_ns + 2)
        with patch('read_ranges.os.fstat', side_effect=[opened, opened]):
            self.assertEqual(read_ranges([(path, 1, 1)])['blocks'][0]['text'], 'old')
        with patch('read_ranges.os.fstat', side_effect=[opened, changed]):
            with self.assertRaisesRegex(ValueError, 'file changed during reading'):
                read_ranges([(path, 1, 1)])

    def test_changed_directory_same_names(self):
        directory = self.root / 'v2'
        directory.mkdir()
        (directory / 'phone.png').write_bytes(b'old')
        (directory / 'other.png').write_bytes(b'old')
        data = record(directory, ['phone.png', 'other.png'], self.report, self.previous)
        self.assertEqual(data['same_bytes'], 1)
        self.assertEqual(data['added'], ['other.png'])
        self.assertEqual(data['omitted'], self.names[:2])

    def test_exclusive_destination(self):
        old = self.previous.read_bytes()
        with self.assertRaises(FileExistsError):
            record(self.root, self.names, self.previous)
        self.assertEqual(self.previous.read_bytes(), old)

    def test_invalid_selection(self):
        for names in ([], [''], ['wide'], ['missing.png'], ['../outside'], ['phone.png', './phone.png'],
                      [str(self.root / 'phone.png')]):
            with self.subTest(names=names), self.assertRaises((ValueError, OSError)):
                record(self.root, names, self.report)
            self.assertFalse(self.report.exists())

    def test_bad_baseline_and_duplicate_keys(self):
        for payload in ('{}', '{"schema":"captures-1","files":{"x":"bad"}}',
                        '{"schema":"captures-1","files":{"x":"' + '0'*64 + '","x":"' + 'a'*64 + '"}}'):
            self.previous.write_text(payload)
            with self.assertRaises(ValueError):
                record(self.root, self.names, self.report, self.previous)
            self.assertFalse(self.report.exists())

    def test_cli_batch_and_errors(self):
        cases = self.root / 'captures.txt'
        cases.write_text('wide/left.png\nphone.png\n', encoding='utf-8-sig')
        args = ['--list', str(cases), '--root', str(self.root), '--report-new', str(self.report),
                '--previous', str(self.previous)]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(args), 1)
        self.assertEqual(json.loads(out.getvalue())['omitted'], ['wide/right.png'])
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(args), 2)
        self.assertIn('run.json', err.getvalue())
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
            main(['--previous', str(self.previous), 'phone.png'])
        self.assertEqual(exc.exception.code, 2)

    def test_legacy_cli(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main([str(self.root / name) for name in self.names]), 0)
        self.assertEqual(json.loads(out.getvalue())['identical_content_groups'], [[1, 2, 3]])


class Defaults(unittest.TestCase):
    def test_one_default_across_codex_tasks(self):
        plus = (PLUS / 'agents/openai.yaml').read_text(encoding='utf-8')
        normal = (ROOT / 'skills/codex-efficiency/agents/openai.yaml').read_text(encoding='utf-8')
        self.assertIn('allow_implicit_invocation: true', plus)
        self.assertNotIn('products:', plus)
        self.assertIn('allow_implicit_invocation: false', normal)
        guidance = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        for expected in ('$codex-efficiency-plus', 'every follow-up', 'non-code request',
                         'Never stack', 'standalone copy', 'apply its essentials directly'):
            self.assertIn(expected, guidance)
        core = (PLUS / 'SKILL.md').read_text(encoding='utf-8')
        for ref in ('workflows.md', 'game-development.md', 'tools.md', 'visual-qa.md'):
            self.assertIn(ref, core)
            self.assertTrue((PLUS / ref).is_file())

    def test_synced_manifests(self):
        portable, legacy = [json.loads((ROOT / path).read_text(encoding='utf-8'))
                            for path in ('plugin.json', '.codex-plugin/plugin.json')]
        for key in ('name', 'version', 'description', 'author'):
            self.assertEqual(portable[key], legacy[key])
        self.assertEqual(portable['extensions']['com.openai']['interface'], legacy['interface'])
        self.assertLessEqual(len(legacy['interface']['shortDescription']), 30)
        self.assertEqual(legacy['skills'], './skills')
