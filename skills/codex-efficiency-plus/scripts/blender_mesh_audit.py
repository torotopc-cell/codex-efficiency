"""Inspect named evaluated meshes at the current frame; no saving or mesh editing."""
import argparse
import json
import math
import sys


def coincident_face_candidates(mesh):
    # Same exact local-space coordinate multiset, regardless of winding.
    # This flags candidates, not general face intersections or UV overlap.
    seen = set()
    duplicates = 0
    for polygon in mesh.polygons:
        coords = [tuple(float(c) for c in mesh.vertices[i].co) for i in polygon.vertices]
        if not all(math.isfinite(c) for v in coords for c in v):
            continue
        key = tuple(sorted(coords))
        if key in seen:
            duplicates += 1
        else:
            seen.add(key)
    return duplicates


def metrics(mesh, coincident=False):
    mesh.calc_loop_triangles()
    vertices = len(mesh.vertices)
    polygons = len(mesh.polygons)
    nonfinite = sum(not all(math.isfinite(float(x)) for x in v.co) for v in mesh.vertices)
    zero = invalid = 0
    for p in mesh.polygons:
        area = float(p.area)
        if not math.isfinite(area):
            invalid += 1
        elif area == 0:
            zero += 1
    result = {'vertices': vertices, 'polygons': polygons, 'triangles': len(mesh.loop_triangles),
            'nonfinite_vertices': nonfinite, 'zero_area_polygons': zero, 'nonfinite_polygon_areas': invalid,
            'uv_layers': [u.name for u in mesh.uv_layers], 'materials': [m.name if m else None for m in mesh.materials]}
    if coincident:
        result['exact_coordinate_face_candidates_after_first'] = coincident_face_candidates(mesh)
    return result


def audit(bpy, names, coincident=False):
    if not names:
        raise ValueError('select at least one exact mesh object name')
    scene = bpy.context.scene
    selected = []
    for name in dict.fromkeys(names):
        obj = scene.objects.get(name)
        if obj is None or obj.type != 'MESH':
            raise ValueError(f'not a mesh object in current scene: {name!r}')
        selected.append(obj)
    graph = bpy.context.evaluated_depsgraph_get()
    rows = []
    for obj in selected:
        evaluated = obj.evaluated_get(graph)
        try:
            mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=graph)
            if mesh is None:
                raise ValueError(f'no evaluated mesh: {obj.name!r}')
            rows.append({'name': obj.name, **metrics(mesh, coincident)})
        finally:
            evaluated.to_mesh_clear()
    return {'schema': 1, 'blender_version': bpy.app.version_string, 'frame': scene.frame_current,
            'objects': rows, 'note': 'Evaluated local mesh at current frame; excludes separate instances, export triangulation, animation, UV overlap and visual quality. Optional coordinate candidates do not detect general intersections or cross-object overlap.'}


def compact(report, destination):
    """Preserve the complete report in a new file before summarizing."""
    keys = ('nonfinite_vertices','zero_area_polygons','nonfinite_polygon_areas',
            'exact_coordinate_face_candidates_after_first')
    rows = report['objects']
    flags = []
    for row in rows:
        issues = {key:row[key] for key in keys if row.get(key)}
        if not row['vertices'] or not row['polygons']:
            issues['empty_surface'] = True
        if issues:
            flags.append({'name':row['name'], **issues})
    raw = json.dumps(report, allow_nan=False, separators=(',', ':'))
    with open(destination, 'x', encoding='utf-8') as f:
        f.write(raw)
    return {'objects':len(rows), 'frame':report['frame'], 'flags':flags,
            'coincident_checked':all(keys[-1] in row for row in rows),
            'note':'Limited diagnostics only. Inspect saved details and verify required asset contracts.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--object', action='append', required=True)
    p.add_argument('--coincident-faces', action='store_true', help='Flag exact-coordinate candidate duplicate faces within each evaluated mesh')
    p.add_argument('--report-new', help='Save complete JSON to a NEW path and print only flags and counts')
    args = p.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    import bpy
    report = audit(bpy, args.object, args.coincident_faces)
    if args.report_new:
        report = compact(report, args.report_new)
    print('CODEX_EFFICIENCY_MESH ' + json.dumps(report, ensure_ascii=True, allow_nan=False, separators=(',', ':')))

if __name__ == '__main__':
    main()
