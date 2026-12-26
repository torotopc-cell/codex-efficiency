import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace as N
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/codex-efficiency-plus/scripts'))
from blender_motion import sample, save


def fixture(positions):
    objects = {'Mover': object(), 'Anchor': object()}
    bounds = N(hard_min=-10, hard_max=10)
    scene = N(frame_current=8, frame_subframe=0.25, name='Test', objects=objects,
              bl_rna=N(properties={'frame_current': bounds}))
    visits = []

    def frame_set(frame, subframe=0):
        scene.frame_current, scene.frame_subframe = frame, subframe

    def graph():
        frame = scene.frame_current
        visits.append(frame)
        evaluated = {}
        for name, original in objects.items():
            x = positions[frame] if name == 'Mover' else 0
            if x is not None:
                matrix = [[1, 0, 0, x], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
                evaluated[name] = N(original=original, matrix_world=matrix)
        return N(objects=evaluated)

    scene.frame_set = frame_set
    return N(context=N(scene=scene, evaluated_depsgraph_get=graph),
             app=N(version_string='mock')), visits


class Motion(unittest.TestCase):
    def test_batch_and_restore(self):
        bpy, visits = fixture([1, 1, 1, 2, 2])
        report = sample(bpy, ['Mover', 'Anchor', 'Mover'], range(5), True)
        self.assertEqual(visits, list(range(5)))
        self.assertEqual(list(report['objects']), ['Mover', 'Anchor'])
        row = report['objects']['Mover']
        self.assertEqual(row['still_spans'], [[0, 2], [3, 4]])
        self.assertEqual(row['world_matrices'][4][3], 2)
        self.assertEqual(row['loop_max_abs_delta'], 1)
        self.assertEqual(report['objects']['Anchor']['loop_max_abs_delta'], 0)
        scene = bpy.context.scene
        self.assertEqual((scene.frame_current, scene.frame_subframe), (8, 0.25))

    def test_gap_does_not_imply_stillness(self):
        bpy, _ = fixture({1: 0, 3: 0, 4: 1e-10})
        row = sample(bpy, ['Mover'], [1, 3, 4])['objects']['Mover']
        self.assertEqual(row['still_spans'], [])
        self.assertNotIn('loop_max_abs_delta', row)

    def test_nonfinite_and_exclusive_report(self):
        bpy, _ = fixture([float('inf'), float('nan'), 1, 1])
        report = sample(bpy, ['Mover'], range(4), True)
        row = report['objects']['Mover']
        self.assertEqual(row['nonfinite_frames'], [0, 1])
        self.assertEqual(row['still_spans'], [[2, 3]])
        self.assertIsNone(row['loop_max_abs_delta'])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'motion.json'
            summary = save(report, path)
            self.assertEqual(summary['details']['Mover'], {
                'still_spans': 1, 'nonfinite_frames': 2, 'loop_max_abs_delta': None})
            with self.assertRaises(FileExistsError):
                save({}, path)
            self.assertEqual(json.loads(path.read_text()), report)

    def test_unavailable_object_restores_time(self):
        bpy, _ = fixture([0, None])
        with self.assertRaisesRegex(ValueError, 'Mover'):
            sample(bpy, ['Mover'], [0, 1])
        scene = bpy.context.scene
        self.assertEqual((scene.frame_current, scene.frame_subframe), (8, 0.25))

    def test_invalid_inputs_before_evaluation(self):
        bpy, visits = fixture({})
        for frames in ([], [0], [0, 0], [0, 2, 1], [-11, -1], [1, 11]):
            with self.assertRaises(ValueError):
                sample(bpy, ['Mover'], frames)
        for names in ([], ['unknown']):
            with self.assertRaises(ValueError):
                sample(bpy, names, [0, 1])
        self.assertFalse(visits)
