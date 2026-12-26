import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/codex-efficiency-plus/scripts'))
from asset_inputs import compare, impact, main, snapshot


def job(name, source, target):
    return {'id': name, 'inputs': [source], 'outputs': [target], 'settings': {}}


class ImpactTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.jobs = [job('rig', 'source', 'bones'), job('clip', './bones', 'action'),
                     job('export', 'action', 'mesh'), job('other', 'tex', 'preview')]
        for name in ('source', 'bones', 'action', 'mesh', 'tex', 'preview'):
            (self.root / name).write_bytes(name.encode())
        self.old = self.snap()

    def snap(self):
        return snapshot(self.root, {'jobs': self.jobs})

    def report(self):
        return impact(self.root, self.old, self.snap())

    def test_equal_is_compact(self):
        r = self.report()
        self.assertEqual((r['job_count'], r['affected_count'], r['affected']), (4, 0, {}))
        self.assertIn('undeclared', r['note'])
        self.assertLess(len(json.dumps(r)), len(json.dumps(compare(self.old, self.snap()))))

    def test_input_propagates_through_unchanged_files(self):
        (self.root / 'source').write_bytes(b'changed')
        self.assertEqual(self.report()['affected'], {
            'rig': ['changed_inputs'], 'clip': ['upstream_changed'], 'export': ['upstream_changed']})

    def test_output_change_keeps_direct_reasons(self):
        (self.root / 'bones').write_bytes(b'edited')
        self.assertEqual(self.report()['affected'], {
            'rig': ['changed_outputs'], 'clip': ['changed_inputs'], 'export': ['upstream_changed']})

    def test_settings_and_fan_out(self):
        self.jobs.append(job('thumb', 'bones', 'render'))
        (self.root / 'render').touch()
        self.old = self.snap()
        self.jobs[0]['settings']['version'] = '2'
        r = self.report()
        self.assertEqual(r['affected_count'], 4)
        self.assertEqual(r['affected']['rig'], ['settings_changed'])
        self.assertEqual(r['affected']['thumb'], ['upstream_changed'])

    def test_removed_producer_with_remaining_output(self):
        self.jobs.pop(0)
        r = self.report()
        self.assertEqual(r['removed_jobs'], ['rig'])
        self.assertEqual((r['job_count'], set(r['affected'])), (3, {'clip', 'export'}))

    def test_new_producer_with_existing_output(self):
        self.jobs.append(job('generate', 'tex', 'source'))
        r = self.report()
        self.assertEqual(r['affected']['generate'], ['new_job'])
        self.assertEqual(set(r['affected']), {'generate', 'rig', 'clip', 'export'})

    def test_renamed_output_keeps_old_edges(self):
        (self.root / 'new').touch()
        self.jobs[0]['outputs'] = ['new']
        self.assertEqual(set(self.report()['affected']), {'rig', 'clip', 'export'})

    def test_missing_in_both_is_still_affected(self):
        (self.root / 'bones').unlink()
        self.old = self.snap()
        self.assertEqual(self.report()['affected'], {
            'rig': ['missing_outputs'], 'clip': ['missing_inputs'], 'export': ['upstream_changed']})

    def test_hard_link_alias(self):
        try:
            (self.root / 'alias').hardlink_to(self.root / 'bones')
        except PermissionError:
            self.skipTest('hard links denied by current sandbox')
        self.jobs[1]['inputs'] = ['alias']
        self.old = self.snap()
        self.jobs[0]['settings']['unit'] = 1
        self.assertEqual(self.report()['affected_count'], 3)

    def test_output_conflicts_and_cycles(self):
        self.jobs[3]['outputs'] = ['./bones']
        with self.assertRaisesRegex(ValueError, 'ambiguous output'):
            self.report()
        self.jobs.pop()
        for source in ('bones', 'mesh'):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, 'cycle'):
                self.jobs[0]['inputs'] = [source]
                self.report()

    def test_invalid_prior_even_for_removed_job(self):
        self.jobs.pop(0)
        rec = self.old['jobs']['rig']
        rec['outputs']['../outside'] = rec['outputs'].pop('bones')
        with self.assertRaisesRegex(ValueError, 'relative project file'):
            self.report()
        rec['outputs'] = {'bones': {'state': 'present'}}
        with self.assertRaisesRegex(ValueError, 'invalid file record'):
            self.report()
        del rec['outputs']
        with self.assertRaisesRegex(ValueError, 'invalid snapshot job'):
            self.report()

    def test_inconsistent_shared_records(self):
        self.old['jobs']['clip']['inputs']['./bones']['size'] += 1
        with self.assertRaisesRegex(ValueError, 'inconsistent snapshot records'):
            self.report()

    def test_cli_and_legacy_comparison(self):
        manifest, prior = self.root / 'jobs.json', self.root / 'previous.json'
        manifest.write_text(json.dumps({'jobs': self.jobs}), encoding='utf-8-sig')
        prior.write_text(json.dumps(self.old), encoding='utf-8')
        args = ['--root', str(self.root), '--manifest', str(manifest)]
        prev = ['--previous', str(prior)]
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
            main(args + ['--impact'])
        self.assertEqual(exc.exception.code, 2)
        for opts, expected in (([], self.old), (prev, compare(self.old, self.snap())),
                               (prev + ['--impact'], self.report())):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(args + opts), 0)
            self.assertEqual(json.loads(out.getvalue()), expected)
        prior.write_text('{"jobs":{},"jobs":{}}', encoding='utf-8')
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(args + prev + ['--impact']), 2)
        self.assertEqual(out.getvalue(), '')
        self.assertIn('duplicate JSON key', err.getvalue())
