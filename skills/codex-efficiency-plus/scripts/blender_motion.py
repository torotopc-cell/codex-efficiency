"""Sample evaluated world transforms in a trusted, disposable Blender session."""
import argparse
import json
import math
import sys


def describe(frames, matrices, loop):
    """Keep row-major samples, marking invalid entries as JSON null."""
    invalid, spans = [], []
    previous = None
    for frame, values in zip(frames, matrices, strict=True):
        if None in values:
            invalid.append(frame)
        elif previous == (frame - 1, values):
            if spans and spans[-1][1] == frame - 1:
                spans[-1][1] = frame
            else:
                spans.append([frame - 1, frame])
        previous = (frame, values)
    row = {'world_matrices': matrices, 'still_spans': spans, 'nonfinite_frames': invalid}
    if loop:
        first, last = matrices[0], matrices[-1]
        row['loop_max_abs_delta'] = (None if None in first or None in last else
                                     max(abs(a - b) for a, b in zip(first, last, strict=True)))
    return row


def sample(bpy, names, frames, loop=False):
    scene = bpy.context.scene
    samples = {name: [] for name in names}
    if not samples or any(scene.objects.get(name) is None for name in samples):
        raise ValueError('select existing scene objects with --object')
    bounds = scene.bl_rna.properties['frame_current']
    if (len(frames) < 2 or frames[0] < bounds.hard_min or frames[-1] > bounds.hard_max
            or any(a >= b for a, b in zip(frames, frames[1:]))):
        raise ValueError('expected at least two strictly increasing frames within Blender limits')

    original, subframe = scene.frame_current, scene.frame_subframe
    try:
        for frame in frames:
            scene.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            if scene.frame_current != frame or scene.frame_subframe != 0:
                raise ValueError(f'frame changed during evaluation: {frame}')
            for name, matrices in samples.items():
                obj = graph.objects.get(name)
                if obj is None or obj.original != scene.objects.get(name):
                    raise ValueError(f'object missing from evaluated view layer: {name!r} at {frame}')
                matrices.append([v if math.isfinite(v) else None
                                 for row in obj.matrix_world for v in row])
    finally:
        scene.frame_set(original, subframe=subframe)

    return {'schema': 1, 'blender_version': bpy.app.version_string, 'scene': scene.name,
            'frames': list(frames), 'objects': {name: describe(frames, data, loop)
                                               for name, data in samples.items()}}


def save(report, path):
    with open(path, 'x', encoding='utf-8') as output:
        json.dump(report, output, allow_nan=False, separators=(',', ':'))
    rows = {}
    for name, row in report['objects'].items():
        counts = {key: len(row[key]) for key in ('still_spans', 'nonfinite_frames') if row[key]}
        if 'loop_max_abs_delta' in row:
            counts['loop_max_abs_delta'] = row['loop_max_abs_delta']
        if counts:
            rows[name] = counts
    return {'frames': len(report['frames']), 'objects': len(report['objects']), 'details': rows,
            'note': 'World transforms only. Exact holds and endpoint differences may be intended. Check playback.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--object', action='append', required=True)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument('--frames', nargs='+', type=int)
    selection.add_argument('--range', nargs=2, type=int, metavar=('FIRST', 'LAST'), help='inclusive')
    parser.add_argument('--loop', action='store_true', help='measure maximum absolute endpoint matrix difference')
    parser.add_argument('--report-new', required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    frames = args.frames if args.frames is not None else range(args.range[0], args.range[1] + 1)
    import bpy
    summary = save(sample(bpy, args.object, frames, args.loop), args.report_new)
    print('CODEX_EFFICIENCY_MOTION ' + json.dumps(summary, allow_nan=False, separators=(',', ':')))


if __name__ == '__main__':
    main()
